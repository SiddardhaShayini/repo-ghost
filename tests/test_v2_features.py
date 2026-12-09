"""Tests for content_miner and v2 entry-point / dead-code detection."""

from pathlib import Path

from repo_ghost.content_miner import mine_file_content, read_readme_lines
from repo_ghost.import_graph import build_import_graph


def test_content_miner_extracts_ast_comments_and_readme(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text(
        "# Demo\n\n`engine.py` runs the core memory loop.\nIt coordinates recall.\n",
        encoding="utf-8",
    )
    target = tmp_path / "engine.py"
    target.write_text(
        "# Core engine module\n"
        '"""Memory engine."""\n\n'
        "class MemoryModel:\n"
        '    """Stores episodes."""\n'
        "    pass\n\n"
        "def consolidate():\n"
        '    """Consolidate memories."""\n'
        "    pass\n",
        encoding="utf-8",
    )
    readme = read_readme_lines(tmp_path)
    info = mine_file_content(target, "engine.py", readme)
    assert info.module_docstring == "Memory engine."
    assert info.class_names == ("MemoryModel",)
    assert info.function_names == ("consolidate",)
    assert info.num_definitions == 2
    assert "Core engine module" in info.top_comments
    assert info.readme_snippet is not None
    assert "engine.py" in info.readme_snippet


def test_entry_point_and_dead_code_detection(tmp_path: Path) -> None:
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "run_job.py").write_text("import core\n", encoding="utf-8")
    (tmp_path / "core.py").write_text("X = 1\n", encoding="utf-8")
    (tmp_path / "unused.py").write_text("Y = 2\n", encoding="utf-8")

    graph = build_import_graph(tmp_path)
    assert graph["scripts/run_job.py"]["is_entry_point"] is True
    assert graph["scripts/run_job.py"]["is_dead_code"] is False
    assert graph["core.py"]["is_dead_code"] is False
    assert graph["core.py"]["imported_by_lines"]["scripts/run_job.py"] == [1]
    assert graph["unused.py"]["is_entry_point"] is False
    assert graph["unused.py"]["is_dead_code"] is True
