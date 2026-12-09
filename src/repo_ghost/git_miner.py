"""Mine git history with plain ``git`` subprocess calls (no GitPython)."""

from __future__ import annotations

import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import TypedDict

MAX_COMMITS_PER_FILE = 100
"""Never keep more than this many commits for a single file."""

DEFAULT_MAX_LOG_COMMITS = 5000
"""Upper bound on commits read by :func:`get_file_history` so huge repos stay fast."""

_FIELD_SEP = "\x1f"
_RECORD_SEP = "\x1e"
_FILES_SEP = "\x1d"
_LOG_FORMAT = "%H%x1f%an%x1f%aI%x1f%s%x1f%B"

# "#123" not preceded by a word char, "&" (HTML entities like &#39;) or "/".
_ISSUE_RE = re.compile(r"(?<![\w&/])#(\d+)\b")


class Commit(TypedDict):
    """One commit as returned by the miner."""

    hash: str
    author: str
    date: str  # ISO 8601, e.g. 2024-03-01T12:00:00+05:30
    message: str  # full message (subject + body)
    subject: str  # first line only


class GitError(RuntimeError):
    """Raised when a git command fails or git is not installed."""


def run_git(repo_path: str | Path, args: list[str], timeout: int = 300) -> str:
    """Run ``git -C <repo_path> <args>`` and return stdout.

    Raises:
        GitError: if git is missing, times out or exits non-zero.
    """
    cmd = ["git", "-c", "core.quotepath=off", "-C", str(repo_path), *args]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdin=subprocess.DEVNULL,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        raise GitError("git is not installed or not on PATH.") from exc
    except subprocess.TimeoutExpired as exc:
        raise GitError(f"git {' '.join(args)} timed out after {timeout}s.") from exc
    if result.returncode != 0:
        raise GitError(result.stderr.strip() or f"git {' '.join(args)} failed.")
    return result.stdout


def is_git_repo(repo_path: str | Path) -> bool:
    """Return True if ``repo_path`` is inside a git work tree."""
    try:
        return run_git(repo_path, ["rev-parse", "--is-inside-work-tree"]).strip() == "true"
    except GitError:
        return False


def has_commits(repo_path: str | Path) -> bool:
    """Return True if the repository has at least one commit."""
    try:
        run_git(repo_path, ["rev-parse", "--verify", "--quiet", "HEAD"])
        return True
    except GitError:
        return False


def is_shallow_repo(repo_path: str | Path) -> bool:
    """Return True if the repo is a shallow clone (history is truncated)."""
    try:
        return run_git(repo_path, ["rev-parse", "--is-shallow-repository"]).strip() == "true"
    except GitError:
        return False


def parse_git_date(value: str | None) -> datetime | None:
    """Parse an ISO 8601 date from git into a timezone-aware datetime."""
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def _to_git_path(repo_path: str | Path, file_path: str | Path) -> str:
    """Return ``file_path`` relative to ``repo_path`` using forward slashes."""
    path = Path(file_path)
    if path.is_absolute():
        try:
            path = path.resolve().relative_to(Path(repo_path).resolve())
        except ValueError:
            pass
    return path.as_posix()


def _parse_commit(raw: str) -> Commit | None:
    """Parse one ``_LOG_FORMAT`` record into a :class:`Commit`."""
    parts = raw.strip("\r\n").split(_FIELD_SEP, 4)
    if len(parts) < 5:
        return None
    commit_hash, author, date, subject, body = parts
    return Commit(
        hash=commit_hash.strip(),
        author=author.strip(),
        date=date.strip(),
        message=body.strip(),
        subject=subject.strip(),
    )


def get_commits_for_file(
    repo_path: str | Path,
    file_path: str | Path,
    limit: int = MAX_COMMITS_PER_FILE,
) -> list[Commit]:
    """Return up to ``limit`` commits that touched ``file_path``, newest first.

    File names with spaces or glob characters are handled via a literal pathspec.
    Returns an empty list if the repo has no commits or git fails.
    """
    rel = _to_git_path(repo_path, file_path)
    try:
        out = run_git(
            repo_path,
            ["log", f"-n{limit}", f"--format=%x1e{_LOG_FORMAT}", "--", f":(literal){rel}"],
        )
    except GitError:
        return []
    commits: list[Commit] = []
    for record in out.split(_RECORD_SEP):
        if not record.strip():
            continue
        commit = _parse_commit(record)
        if commit is not None:
            commits.append(commit)
    return commits


def get_file_history(
    repo_path: str | Path,
    max_commits: int = DEFAULT_MAX_LOG_COMMITS,
    per_file_limit: int = MAX_COMMITS_PER_FILE,
) -> dict[str, list[Commit]]:
    """Map every file path (relative, forward slashes) to its commits, newest first.

    Uses a single ``git log --name-only`` call, so it stays fast on large repos.
    Each file keeps at most ``per_file_limit`` commits.
    """
    if not has_commits(repo_path):
        return {}
    out = run_git(
        repo_path,
        [
            "log",
            f"-n{max_commits}",
            "--relative",
            "--name-only",
            f"--format=%x1e{_LOG_FORMAT}%x1d",
            "--",
            ".",
        ],
    )
    history: dict[str, list[Commit]] = {}
    for record in out.split(_RECORD_SEP):
        if not record.strip():
            continue
        header, sep, files_blob = record.partition(_FILES_SEP)
        if not sep:
            continue
        commit = _parse_commit(header)
        if commit is None:
            continue
        for line in files_blob.splitlines():
            name = line.rstrip("\r")
            if not name.strip():
                continue
            commits = history.setdefault(name, [])
            if len(commits) < per_file_limit:
                commits.append(commit)
    return history


def get_blame_info(repo_path: str | Path, file_path: str | Path) -> tuple[str | None, str | None]:
    """Return ``(last_author, last_date_iso)`` for the most recently changed line.

    Uses ``git blame --line-porcelain``. Returns ``(None, None)`` if the file is
    untracked, the repo has no commits, or git fails.
    """
    rel = _to_git_path(repo_path, file_path)
    try:
        out = run_git(repo_path, ["blame", "--line-porcelain", "--", rel])
    except GitError:
        return None, None

    latest_time = -1
    latest_author: str | None = None
    current_hash = ""
    author: str | None = None
    for line in out.splitlines():
        if line.startswith("\t"):
            continue  # source line content
        first, _, rest = line.partition(" ")
        if len(first) == 40 and all(c in "0123456789abcdef" for c in first):
            current_hash = first
        elif first == "author":
            author = rest
        elif first == "author-time":
            if set(current_hash) == {"0"}:
                continue  # uncommitted change
            try:
                timestamp = int(rest)
            except ValueError:
                continue
            if timestamp > latest_time:
                latest_time, latest_author = timestamp, author

    if latest_author is None or latest_time < 0:
        return None, None
    date = datetime.fromtimestamp(latest_time, tz=timezone.utc).isoformat()
    return latest_author, date


def extract_issue_refs(message: str) -> list[str]:
    """Extract issue references like ``#231`` from a commit message.

    Catches plain ``#123`` as well as ``fixes #123`` / ``closes #45``.
    Returns unique refs in order of first appearance.
    """
    refs: list[str] = []
    for match in _ISSUE_RE.finditer(message or ""):
        ref = f"#{match.group(1)}"
        if ref not in refs:
            refs.append(ref)
    return refs