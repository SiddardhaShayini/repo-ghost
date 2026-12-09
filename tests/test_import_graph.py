"""Tests for the import graph."""

from pathlib import Path

from repo_ghost.import_graph import build_import_graph, build_import_graph_detailed


def _write(root: Path, rel: str, content: str) -> None:
    path = root.joinpath(*rel.split("/"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_a_imports_b(tmp_path: Path) -> None:
    _write(tmp_path, "a.py", "import b\n")
    _write(tmp_path, "b.py", "VALUE = 1\n")
    graph = build_import_graph(tmp_path)
    assert graph["a.py"]["imports"] == ["b.py"]
    assert graph["b.py"]["imported_by"] == ["a.py"]
    assert graph["a.py"]["imported_by"] == []


def test_from_import(tmp_path: Path) -> None:
    _write(tmp_path, "a.py", "from b import VALUE\n")
    _write(tmp_path, "b.py", "VALUE = 1\n")
    graph = build_import_graph(tmp_path)
    assert graph["b.py"]["imported_by"] == ["a.py"]


def test_syntax_error_file_is_skipped(tmp_path: Path) -> None:
    _write(tmp_path, "a.py", "import b\n")
    _write(tmp_path, "b.py", "VALUE = 1\n")
    _write(tmp_path, "broken.py", "def oops(:\n    pass\n")
    graph, skipped = build_import_graph_detailed(tmp_path)
    assert "broken.py" not in graph
    assert skipped == ["broken.py"]
    assert graph["b.py"]["imported_by"] == ["a.py"]


def test_stdlib_and_third_party_are_ignored(tmp_path: Path) -> None:
    _write(tmp_path, "a.py", "import os\nimport sys\nimport numpy\nfrom collections import OrderedDict\n")
    graph = build_import_graph(tmp_path)
    assert graph["a.py"]["imports"] == []


def test_relative_imports(tmp_path: Path) -> None:
    _write(tmp_path, "pkg/__init__.py", "")
    _write(tmp_path, "pkg/core.py", "from . import helpers\nfrom .utils import tool\n")
    _write(tmp_path, "pkg/helpers.py", "")
    _write(tmp_path, "pkg/utils.py", "def tool():\n    return 1\n")
    _write(tmp_path, "pkg/sub/__init__.py", "")
    _write(tmp_path, "pkg/sub/deep.py", "from .. import core\nfrom ..utils import tool\n")
    graph = build_import_graph(tmp_path)
    assert graph["pkg/core.py"]["imports"] == ["pkg/helpers.py", "pkg/utils.py"]
    assert graph["pkg/sub/deep.py"]["imports"] == ["pkg/core.py", "pkg/utils.py"]
    assert graph["pkg/utils.py"]["imported_by"] == ["pkg/core.py", "pkg/sub/deep.py"]


def test_src_layout_and_tests_are_marked(tmp_path: Path) -> None:
    _write(tmp_path, "src/mypkg/__init__.py", "")
    _write(tmp_path, "src/mypkg/a.py", "from mypkg.b import x\n")
    _write(tmp_path, "src/mypkg/b.py", "x = 1\n")
    _write(tmp_path, "tests/test_a.py", "import mypkg.a\n")
    graph = build_import_graph(tmp_path)
    assert graph["src/mypkg/b.py"]["imported_by"] == ["src/mypkg/a.py"]
    assert graph["src/mypkg/a.py"]["imported_by"] == ["tests/test_a.py"]
    assert graph["tests/test_a.py"]["is_test"] is True
    assert graph["src/mypkg/a.py"]["is_test"] is False


def test_skips_virtualenvs_and_caches(tmp_path: Path) -> None:
    _write(tmp_path, "main.py", "")
    _write(tmp_path, ".venv/lib/x.py", "")
    _write(tmp_path, "venv/y.py", "")
    _write(tmp_path, "__pycache__/z.py", "")
    _write(tmp_path, ".git/hooks/h.py", "")
    assert list(build_import_graph(tmp_path)) == ["main.py"]