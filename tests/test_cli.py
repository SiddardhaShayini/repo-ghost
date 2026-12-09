"""End-to-end tests for the CLI."""

from pathlib import Path

import pytest

from repo_ghost.cli import is_remote_url, main, repo_name_from_source


def test_nonexistent_path_is_a_clean_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(tmp_path / "nope")]) == 1
    assert "Path does not exist" in capsys.readouterr().err


def test_empty_folder_is_a_clean_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    assert main([str(empty), "--output", str(tmp_path / "WHY.md")]) == 1
    assert "No Python files found" in capsys.readouterr().err


def test_runs_without_git_history(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    project = tmp_path / "proj"
    project.mkdir()
    (project / "a.py").write_text("import b\n", encoding="utf-8")
    (project / "b.py").write_text("VALUE = 1\n", encoding="utf-8")
    out = tmp_path / "WHY.md"

    assert main([str(project), "--output", str(out), "--top", "5"]) == 0

    text = out.read_text(encoding="utf-8")
    assert text.startswith("# Repo Ghost Report for proj")
    assert "| File | Score | Risk | Dependents | Last Change |" in text
    assert "## `b.py` — GHOST SCORE:" in text
    assert "- Imported by: `a.py`" in text
    stdout = capsys.readouterr().out
    for step in ("Mining git history...", "Building import graph...", "Scoring...", "Writing"):
        assert step in stdout


def test_url_helpers() -> None:
    assert is_remote_url("https://github.com/user/my-repo")
    assert is_remote_url("git@github.com:user/my-repo.git")
    assert not is_remote_url("./my-repo")
    assert repo_name_from_source("https://github.com/user/my-repo.git", Path(".")) == "my-repo"