"""Tests for the git miner. They create real throwaway git repos."""

import shutil
import subprocess
from pathlib import Path

import pytest

from repo_ghost.git_miner import (
    extract_issue_refs,
    get_blame_info,
    get_commits_for_file,
    get_file_history,
    has_commits,
    is_git_repo,
)

requires_git = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.name", "Test Author")
    _git(tmp_path, "config", "user.email", "test@example.com")
    _git(tmp_path, "config", "commit.gpgsign", "false")
    return tmp_path


def _commit(repo: Path, rel: str, content: str, message: str) -> None:
    (repo / rel).write_text(content, encoding="utf-8")
    _git(repo, "add", "--", rel)
    _git(repo, "commit", "-q", "-m", message)


@requires_git
def test_get_commits_for_file_returns_two(repo: Path) -> None:
    _commit(repo, "app.py", "x = 1\n", "Add app module")
    _commit(repo, "app.py", "x = 2\n", "Fix rounding bug, fixes #123")
    commits = get_commits_for_file(repo, "app.py")
    assert len(commits) == 2
    assert commits[0]["subject"] == "Fix rounding bug, fixes #123"
    assert commits[1]["subject"] == "Add app module"
    assert commits[0]["author"] == "Test Author"
    assert set(commits[0]) == {"hash", "author", "date", "message", "subject"}


@requires_git
def test_file_with_spaces_in_name(repo: Path) -> None:
    _commit(repo, "my module.py", "x = 1\n", "Add spaced file")
    assert len(get_commits_for_file(repo, "my module.py")) == 1
    assert "my module.py" in get_file_history(repo)


@requires_git
def test_get_file_history(repo: Path) -> None:
    _commit(repo, "a.py", "1\n", "first a")
    _commit(repo, "b.py", "1\n", "first b")
    _commit(repo, "a.py", "2\n", "second a")
    history = get_file_history(repo)
    assert [c["subject"] for c in history["a.py"]] == ["second a", "first a"]
    assert [c["subject"] for c in history["b.py"]] == ["first b"]


@requires_git
def test_get_blame_info(repo: Path) -> None:
    _commit(repo, "app.py", "x = 1\n", "Add app")
    author, date = get_blame_info(repo, "app.py")
    assert author == "Test Author"
    assert date is not None


@requires_git
def test_repo_without_commits(repo: Path) -> None:
    assert is_git_repo(repo)
    assert not has_commits(repo)
    assert get_file_history(repo) == {}
    assert get_commits_for_file(repo, "missing.py") == []
    assert get_blame_info(repo, "missing.py") == (None, None)


def test_plain_folder_is_not_a_repo(tmp_path: Path) -> None:
    assert not is_git_repo(tmp_path)


def test_extract_issue_refs_fixes() -> None:
    assert extract_issue_refs("fixes #123") == ["#123"]


def test_extract_issue_refs_multiple_and_unique() -> None:
    assert extract_issue_refs("Closes #231, refs #45 (see #231 again)") == ["#231", "#45"]


def test_extract_issue_refs_none() -> None:
    assert extract_issue_refs("") == []
    assert extract_issue_refs("Refactor scoring") == []
    assert extract_issue_refs("escape &#39; and color #fff") == []