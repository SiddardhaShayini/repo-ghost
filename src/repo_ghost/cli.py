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
from repo_ghost.ai_writer import AIWriter
from repo_ghost.content_miner import mine_file_content, read_readme_lines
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


def analyze_repo(
    repo_path: Path,
    log: Logger = print,
    verbose: bool = False,
) -> tuple[list[ScoredFile], dict[str, list[Commit]], int]:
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
    readme_lines = read_readme_lines(repo_path)
    candidates = [p for p, node in graph.items() if not node["is_test"]] or list(graph)
    scored: list[ScoredFile] = []
    for rel in candidates:
        node = graph[rel]
        commits = git_data.get(rel, [])
        last_change = commits[0]["date"] if commits else None
        if not commits and history_available:
            _author, last_change = get_blame_info(repo_path, rel)
        metrics = measure_source(repo_path / Path(rel))
        try:
            with open(repo_path / Path(rel), encoding="utf-8", errors="replace") as fh:
                loc = len(fh.readlines())
        except OSError:
            loc = metrics.lines_of_code
        content_info = mine_file_content(repo_path / Path(rel), rel, readme_lines)
        num_authors = len({c["author"] for c in commits})
        importers = node["imported_by"]
        is_central = (
            any("src" in Path(p).parts for p in importers)
            and any(("tests" in Path(p).parts or "test" in Path(p).parts) for p in importers)
            and any("scripts" in Path(p).parts for p in importers)
        )
        has_docstring = bool(content_info.module_docstring)
        if verbose:
            log(
                f"  [verbose] {rel}: dependents={len(importers)}, loc={loc}, "
                f"has_docstring={has_docstring}, func_class_count={content_info.num_definitions}, "
                f"is_central={is_central}, comment_ratio={metrics.comment_ratio}"
            )
        result = calculate_ghost_score(
            {
                "commit_count": len(commits),
                "days_since_last_change": _days_since(last_change, now),
                "num_dependents": len(importers),
                "lines_of_code": loc,
                "comment_ratio": metrics.comment_ratio,
                "num_authors": num_authors,
                "func_class_count": content_info.num_definitions,
                "has_docstring": has_docstring,
                "is_entry_point": node["is_entry_point"],
                "is_central": is_central,
            }
        )
        scored.append(
            ScoredFile(
                path=rel,
                score=result.score,
                risk_level=result.risk_level,
                reason_tags=list(result.reason_tags),
                imported_by=list(importers),
                num_dependents=len(importers),
                commit_count=len(commits),
                num_authors=num_authors,
                lines_of_code=metrics.lines_of_code,
                last_change=last_change,
                is_entry_point=node["is_entry_point"],
                is_dead_code=node["is_dead_code"],
                why_source="git" if len(commits) > 3 else "inferred",
                content_info=content_info,
            )
        )
    scored.sort(key=lambda f: (0 if f["risk_level"] == "GHOST" else 1, -f["num_dependents"], -f["score"], f["path"]))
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
    parser.add_argument(
        "--explain", default=None, metavar="FILE", help="Show a deep dive for one file (functions, commits, dependents)."
    )
    parser.add_argument("--verbose", action="store_true", help="Print per-file scoring inputs.")
    parser.add_argument("--ai", action="store_true", help="Use a local AI model to write WHY explanations.")
    parser.add_argument(
        "--ai-backend",
        default="ollama",
        choices=("ollama", "hf"),
        help="Local AI backend (default: ollama).",
    )
    parser.add_argument(
        "--ai-model",
        default=None,
        help="AI model name (default: qwen2.5:0.5b for ollama, Qwen/Qwen2.5-0.5B-Instruct for hf).",
    )
    parser.add_argument(
        "--ai-top",
        type=_positive_int,
        default=10,
        help="Only generate AI WHY for the top N files (default: 10).",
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


def _print_explain(repo_path: Path, target_file: str, scored: list[ScoredFile], git_data: dict[str, list[Commit]]) -> None:
    """Print a deep dive for a single file."""
    norm = target_file.replace("\\", "/").lstrip("./")
    match = next((f for f in scored if f["path"] == norm), None)
    if match is None:
        raise RepoGhostError(f"File not found in analysed Python files: {target_file}")

    graph, _ = build_import_graph_detailed(repo_path)
    node = graph.get(norm)
    info = match.get("content_info")
    commits = git_data.get(norm, [])

    print(f"=== EXPLAIN: {norm} ===")
    print(f"Score: {match['score']}/100 [{match['risk_level']}] | WHY source: {match.get('why_source', 'git')}")
    print(f"Signals: {', '.join(match['reason_tags']) or 'none'}")
    print()

    print("CLASSES & FUNCTIONS:")
    if info and info.class_names:
        print(f"  Classes ({len(info.class_names)}): {', '.join(info.class_names)}")
    if info and info.function_names:
        print(f"  Functions ({len(info.function_names)}): {', '.join(info.function_names)}")
    if not info or (not info.class_names and not info.function_names):
        print("  (none)")
    print()

    print(f"DEPENDENTS ({match['num_dependents']}):")
    if node and node["imported_by"]:
        lines_map = node.get("imported_by_lines", {})
        for dep in node["imported_by"]:
            lns = lines_map.get(dep, [])
            ln_str = ", ".join(str(x) for x in lns) if lns else "?"
            print(f"  - {dep} (line {ln_str})")
    else:
        print("  (none)")
    print()

    print(f"COMMITS ({len(commits)}):")
    if commits:
        for c in commits:
            print(f"  - {c['date'][:10]} {c['author']}: {c['subject']}")
    else:
        print("  (none)")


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
        scored, git_data, total = analyze_repo(repo_path, print, verbose=args.verbose)

        if args.explain:
            _print_explain(repo_path, args.explain, scored, git_data)
            return 0

        ai_footer = "Template mode (no AI)"
        if args.ai:
            writer = AIWriter(backend=args.ai_backend, model=args.ai_model)
            if args.ai_backend == "ollama" and not writer.is_available():
                print(
                    "Ollama not running. Run: ollama pull qwen2.5:0.5b && ollama serve. "
                    "Falling back to template WHY for all files."
                )
            else:
                ai_targets = scored[: args.ai_top]
                used_ai = False
                for idx, item in enumerate(ai_targets, start=1):
                    print(f"AI writing WHY for {Path(item['path']).name}... [{idx}/{len(ai_targets)}]")
                    info = item.get("content_info")
                    classes_str = ", ".join(info.class_names[:5]) if info and info.class_names else "none"
                    funcs_str = ", ".join(f"{fn}()" for fn in info.function_names[:5]) if info and info.function_names else "none"
                    ai_text = writer.generate_why(
                        {
                            "file_path": item["path"],
                            "classes": classes_str,
                            "functions": funcs_str,
                            "docstring": (info.module_docstring if info and info.module_docstring else "none"),
                            "dependents": item["num_dependents"],
                        }
                    )
                    if ai_text:
                        item["ai_why"] = ai_text
                        used_ai = True
                    elif args.verbose:
                        print(f"  [verbose] {item['path']}: (template fallback)")
                if used_ai:
                    backend_label = "Ollama (local)" if writer.backend == "ollama" else "Hugging Face (CPU)"
                    ai_footer = f"AI Model: {writer.model} via {backend_label}"

        output = Path(args.output).expanduser()
        print(f"Writing {output}...")
        report = generate_why_md(
            scored,
            repo_name,
            git_data,
            top=args.top,
            shallow=is_shallow_repo(repo_path),
            ai_footer=ai_footer,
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