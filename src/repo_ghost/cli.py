"""Command-line interface for Repo Ghost."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from repo_ghost import __version__
from repo_ghost.git_miner import (
    Commit,
    GitError,
    get_blame_info,
    get_file_history,
    has_commits,
    is_git_repo,
    is_shallow_repo,
    parse_git_date,
)
from repo_ghost.import_graph import build_import_graph_detailed
from repo_ghost.reporter import ScoredFile, generate_why_md
from repo_ghost.scorer import calculate_ghost_score, measure_source

SUPPORTED_LANGUAGES = ("python",)
CLONE_DEPTH = 100
_REMOTE_RE = re.compile(r"^(https?://|ssh://|git://|git@)", re.IGNORECASE)

Logger = Callable[[str], None]


class RepoGhostError(Exception):
    """A user-facing error printed cleanly, without a traceback."""


def is_remote_url(source: str) -> bool:
    """Return True if ``source`` looks like a git URL (GitHub or otherwise)."""
    return bool(_REMOTE_RE.match(source.strip()))


def repo_name_from_source(source: str, local_path: Path) -> str:
    """Derive a display name from a URL or a local folder."""
    if is_remote_url(source):
        name = source.strip().rstrip("/").split("/")[-1].split(":")[-1]
        if name.endswith(".git"):
            name = name[:-4]
        return name or "repository"
    return local_path.resolve().name or str(local_path)


def clone_repo(url: str, destination: Path) -> None:
    """Shallow-clone ``url`` into ``destination`` (``git clone --depth 100``)."""
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    cmd = ["git", "clone", "--depth", str(CLONE_DEPTH), "--quiet", url, str(destination)]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            stdin=subprocess.DEVNULL,
            timeout=900,
            check=False,
        )
    except FileNotFoundError as exc:
        raise RepoGhostError("git is not installed or not on PATH (needed to clone URLs).") from exc
    except subprocess.TimeoutExpired as exc:
        raise RepoGhostError(f"Cloning {url} timed out.") from exc
    if result.returncode != 0:
        detail = result.stderr.strip().splitlines()
        raise RepoGhostError(f"Could not clone {url}: {detail[-1] if detail else 'unknown error'}")


def _make_writable_and_retry(func: Callable[..., Any], path: str, _exc: Any) -> None:
    """rmtree error handler: git objects are read-only on Windows."""
    os.chmod(path, stat.S_IWRITE)
    func(path)


def remove_tree(path: Path) -> None:
    """Delete a folder tree, coping with read-only files on Windows."""
    if not path.exists():
        return
    try:
        if sys.version_info >= (3, 12):
            shutil.rmtree(path, onexc=_make_writable_and_retry)
        else:
            shutil.rmtree(path, onerror=_make_writable_and_retry)
    except OSError:
        pass  # best effort; the OS cleans temp eventually


def _days_since(iso: str | None, now: datetime) -> int | None:
    """Whole days between ``iso`` and ``now``."""
    parsed = parse_git_date(iso)
    if parsed is None:
        return None
    return max(0, (now - parsed).days)


def mine_history(repo_path: Path, log: Logger) -> tuple[dict[str, list[Commit]], bool]:
    """Read git history, degrading gracefully when there is none."""
    log("Mining git history...")
    if not is_git_repo(repo_path):
        log("  Warning: not a git repository (or git not installed). Scoring from code structure only.")
        return {}, False
    if not has_commits(repo_path):
        log("  Warning: this git repository has no commits yet. Scoring from code structure only.")
        return {}, False
    try:
        return get_file_history(repo_path), True
    except GitError as exc:
        log(f"  Warning: could not read git history ({exc}). Continuing without it.")
        return {}, False


def analyze_repo(repo_path: Path, log: Logger = print) -> tuple[list[ScoredFile], dict[str, list[Commit]], int]:
    """Run the full pipeline and return ``(scored_files, git_data, files_analysed)``.

    ``scored_files`` is sorted by Ghost Score, highest first. Test files are parsed
    (so their imports count as dependents) but not ranked, unless the repo has
    nothing else.

    Raises:
        RepoGhostError: if the folder has no Python files.
    """
    git_data, history_available = mine_history(repo_path, log)

    log("Building import graph...")
    graph, skipped = build_import_graph_detailed(repo_path)
    if skipped:
        preview = ", ".join(skipped[:3]) + (" ..." if len(skipped) > 3 else "")
        log(f"  Skipped {len(skipped)} file(s) with syntax errors: {preview}")
    if not graph:
        raise RepoGhostError(f"No Python files found in {repo_path}. Nothing to analyse.")

    log("Scoring...")
    now = datetime.now(timezone.utc)
    candidates = [p for p, node in graph.items() if not node["is_test"]] or list(graph)
    scored: list[ScoredFile] = []
    for rel in candidates:
        node = graph[rel]
        commits = git_data.get(rel, [])
        last_change = commits[0]["date"] if commits else None
        if not commits and history_available:
            _author, last_change = get_blame_info(repo_path, rel)
        metrics = measure_source(repo_path / Path(rel))
        num_authors = len({c["author"] for c in commits})
        result = calculate_ghost_score(
            {
                "commit_count": len(commits),
                "days_since_last_change": _days_since(last_change, now),
                "num_dependents": len(node["imported_by"]),
                "lines_of_code": metrics.lines_of_code,
                "comment_ratio": metrics.comment_ratio,
                "num_authors": num_authors,
            }
        )
        scored.append(
            ScoredFile(
                path=rel,
                score=result.score,
                risk_level=result.risk_level,
                reason_tags=list(result.reason_tags),
                imported_by=list(node["imported_by"]),
                num_dependents=len(node["imported_by"]),
                commit_count=len(commits),
                num_authors=num_authors,
                lines_of_code=metrics.lines_of_code,
                last_change=last_change,
            )
        )
    scored.sort(key=lambda f: (-f["score"], -f["num_dependents"], f["path"]))
    return scored, git_data, len(graph)


def _positive_int(value: str) -> int:
    """argparse type for --top."""
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"expected a whole number, got {value!r}") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="repo-ghost",
        description="Explain WHY code exists: writes a WHY.md listing risky, ghost and safe files.",
    )
    parser.add_argument("path_or_url", help="Local repo folder or a GitHub/git URL.")
    parser.add_argument("--output", default="WHY.md", help="Report file to write (default: WHY.md).")
    parser.add_argument("--top", type=_positive_int, default=20, help="How many files to report (default: 20).")
    parser.add_argument(
        "--language", default="python", choices=SUPPORTED_LANGUAGES, help="Language to analyse (v1: python only)."
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _configure_console() -> None:
    """Never crash on Windows consoles that can't print some characters."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(errors="replace")
            except (ValueError, OSError):
                pass


def _print_summary(scored: list[ScoredFile], top: int, total: int, output: Path) -> None:
    """Print a short console summary of the report."""
    shown = scored[:top]
    print(f"Done. Analysed {total} Python file(s); wrote the top {len(shown)} to {output}")
    print()
    print(f"  {'SCORE':>5}  {'RISK':<5}  {'DEPS':>4}  FILE")
    for item in shown:
        print(f"  {item['score']:>5}  {item['risk_level']:<5}  {item['num_dependents']:>4}  {item['path']}")


def main(argv: list[str] | None = None) -> int:
    """Run the CLI. Returns a process exit code."""
    _configure_console()
    args = build_parser().parse_args(argv)
    temp_dir: Path | None = None
    try:
        source: str = args.path_or_url
        if is_remote_url(source):
            print("Cloning...")
            temp_dir = Path(tempfile.mkdtemp(prefix="repo-ghost-"))
            repo_path = temp_dir / "repo"
            clone_repo(source, repo_path)
        else:
            repo_path = Path(source).expanduser()
            if not repo_path.exists():
                raise RepoGhostError(f"Path does not exist: {source}")
            if not repo_path.is_dir():
                raise RepoGhostError(f"Not a folder: {source}")
            repo_path = repo_path.resolve()

        repo_name = repo_name_from_source(source, repo_path)
        scored, git_data, total = analyze_repo(repo_path, print)

        output = Path(args.output).expanduser()
        print(f"Writing {output}...")
        report = generate_why_md(
            scored, repo_name, git_data, top=args.top, shallow=is_shallow_repo(repo_path)
        )
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report, encoding="utf-8")
        _print_summary(scored, args.top, total, output)
        return 0
    except RepoGhostError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130
    finally:
        if temp_dir is not None:
            remove_tree(temp_dir)


if __name__ == "__main__":
    sys.exit(main())