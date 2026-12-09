"""Build a local import graph for Python files using the ``ast`` module."""

from __future__ import annotations

import ast
import os
import warnings
from collections.abc import Iterable
from pathlib import Path, PurePosixPath
from typing import TypedDict

SKIP_DIRS = frozenset(
    {
        "__pycache__", ".venv", "venv", "env", ".git", ".hg", ".svn", ".tox", ".nox",
        ".mypy_cache", ".pytest_cache", ".ruff_cache", "node_modules", "build", "dist",
        "site-packages", ".eggs",
    }
)
"""Directory names that are never scanned."""

TEST_DIR_NAMES = frozenset({"tests", "test", "testing"})
EXTRA_SOURCE_ROOTS = ("src", "lib")
"""Extra folders treated as import roots (for src-layout projects)."""


class GraphNode(TypedDict):
    """Import information for one file."""

    imports: list[str]
    imported_by: list[str]
    imported_by_lines: dict[str, list[int]]
    is_test: bool
    is_entry_point: bool
    is_dead_code: bool


def should_skip_dir(name: str) -> bool:
    """Return True if a directory with this name should not be scanned."""
    return name in SKIP_DIRS or name.endswith(".egg-info") or (name.startswith(".") and len(name) > 1)


def is_test_file(rel_path: str) -> bool:
    """Return True if a repo-relative path looks like a test file."""
    path = PurePosixPath(rel_path)
    if any(part in TEST_DIR_NAMES for part in path.parts[:-1]):
        return True
    name = path.name
    return name.startswith("test_") or name.endswith("_test.py") or name == "conftest.py"


def iter_python_files(repo_path: str | Path) -> list[Path]:
    """Return all ``.py`` files under ``repo_path``, skipping virtualenvs, caches and ``.git``."""
    root = Path(repo_path)
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if not should_skip_dir(d))
        for filename in filenames:
            if filename.endswith(".py"):
                found.append(Path(dirpath) / filename)
    return sorted(found)


def _parse_file(path: Path) -> ast.Module | None:
    """Parse a Python file, returning None on syntax/encoding errors."""
    try:
        source = path.read_bytes()
    except OSError:
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return ast.parse(source, filename=str(path))
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            return None


def _module_candidates(base: PurePosixPath, dotted: str) -> list[str]:
    """Possible repo-relative files for module ``dotted`` under ``base``."""
    parts = [p for p in dotted.split(".") if p]
    target = base.joinpath(*parts)
    candidates: list[str] = []
    if parts:
        candidates.append(target.parent.joinpath(f"{target.name}.py").as_posix())
    candidates.append(target.joinpath("__init__.py").as_posix())
    return candidates


class _Resolver:
    """Resolves module names to files that exist in the repo."""

    def __init__(self, known_files: Iterable[str]) -> None:
        self.known = set(known_files)

    def find(self, base: PurePosixPath, dotted: str) -> str | None:
        """Return the file for ``dotted`` under ``base``, or None."""
        for candidate in _module_candidates(base, dotted):
            if candidate in self.known:
                return candidate
        return None

    def find_with_prefixes(self, base: PurePosixPath, dotted: str) -> str | None:
        """Like :meth:`find`, falling back to shorter prefixes (``a.b.c`` -> ``a.b`` -> ``a``)."""
        parts = [p for p in dotted.split(".") if p]
        for n in range(len(parts), 0, -1):
            hit = self.find(base, ".".join(parts[:n]))
            if hit:
                return hit
        return None

    @staticmethod
    def absolute_roots(rel_file: str) -> list[PurePosixPath]:
        """Folders an absolute import may be resolved from, in priority order."""
        roots = [PurePosixPath(rel_file).parent, PurePosixPath("."), *map(PurePosixPath, EXTRA_SOURCE_ROOTS)]
        unique: list[PurePosixPath] = []
        for root in roots:
            if root not in unique:
                unique.append(root)
        return unique


def _resolve_from(resolver: _Resolver, roots: list[PurePosixPath], module: str, names: list[str]) -> set[str]:
    """Resolve ``from <module> import <names>`` against the first root that matches."""
    for root in roots:
        found: set[str] = set()
        needs_module = not names
        for name in names:
            sub = resolver.find(root, f"{module}.{name}" if module else name)
            if sub:
                found.add(sub)
            else:
                needs_module = True
        if needs_module:
            module_hit = resolver.find_with_prefixes(root, module) if module else resolver.find(root, "")
            if module_hit:
                found.add(module_hit)
        if found:
            return found
    return set()


_CLI_LIBS = frozenset({"argparse", "click", "fire"})


def _has_main_guard(tree: ast.Module) -> bool:
    """Return True if ``tree`` contains ``if __name__ == '__main__':``."""
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and isinstance(node.test, ast.Compare):
            left = node.test.left
            if (
                isinstance(left, ast.Name)
                and left.id == "__name__"
                and len(node.test.ops) == 1
                and isinstance(node.test.ops[0], ast.Eq)
                and len(node.test.comparators) == 1
                and isinstance(node.test.comparators[0], ast.Constant)
                and node.test.comparators[0].value == "__main__"
            ):
                return True
    return False


def _imports_cli_lib(tree: ast.Module) -> bool:
    """Return True if ``tree`` imports ``argparse``, ``click``, or ``fire``."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in _CLI_LIBS:
                    return True
        elif isinstance(node, ast.ImportFrom) and node.module:
            if node.module.split(".")[0] in _CLI_LIBS:
                return True
    return False


def is_entry_point_file(rel_path: str, tree: ast.Module | None = None) -> bool:
    """Return True if ``rel_path`` is an entry point (script, CLI, or ``__main__``)."""
    path = PurePosixPath(rel_path)
    if rel_path.startswith("scripts/"):
        return True
    name = path.name
    if name in {"cli.py", "main.py", "__main__.py"} or name.startswith("run_"):
        return True
    if tree is not None and (_has_main_guard(tree) or _imports_cli_lib(tree)):
        return True
    return False


def _dynamic_import_targets(trees: dict[str, ast.Module]) -> set[str]:
    """Find string literals passed to ``importlib.import_module`` or ``__import__``."""
    mentioned: set[str] = set()
    for tree in trees.values():
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and node.args:
                func_name = ""
                if isinstance(node.func, ast.Name):
                    func_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    func_name = node.func.attr
                if func_name in {"import_module", "__import__"}:
                    first = node.args[0]
                    if isinstance(first, ast.Constant) and isinstance(first.value, str):
                        mentioned.add(first.value)
    return mentioned


def _imports_for_with_lines(tree: ast.Module, rel_file: str, resolver: _Resolver) -> dict[str, list[int]]:
    """Return local files imported by ``rel_file`` mapped to import line numbers."""
    targets: dict[str, set[int]] = {}
    file_dir = PurePosixPath(rel_file).parent
    roots = resolver.absolute_roots(rel_file)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                for root in roots:
                    hit = resolver.find_with_prefixes(root, alias.name)
                    if hit and hit != rel_file:
                        targets.setdefault(hit, set()).add(node.lineno)
                        break
        elif isinstance(node, ast.ImportFrom):
            names = [alias.name for alias in node.names if alias.name != "*"]
            module = node.module or ""
            if node.level:
                base = file_dir
                for _ in range(node.level - 1):
                    base = base.parent
                hits = _resolve_from(resolver, [base], module, names)
            else:
                hits = _resolve_from(resolver, roots, module, names)
            for hit in hits:
                if hit != rel_file:
                    targets.setdefault(hit, set()).add(node.lineno)

    return {k: sorted(v) for k, v in targets.items()}


def _imports_for(tree: ast.Module, rel_file: str, resolver: _Resolver) -> set[str]:
    """Return local files imported by ``rel_file``."""
    return set(_imports_for_with_lines(tree, rel_file, resolver).keys())


def build_import_graph_detailed(repo_path: str | Path) -> tuple[dict[str, GraphNode], list[str]]:
    """Build the import graph and also return files skipped due to syntax errors.

    Returns:
        ``(graph, skipped)`` where graph maps repo-relative paths (forward slashes)
        to :class:`GraphNode` and ``skipped`` lists unparseable files.
    """
    root = Path(repo_path)
    trees: dict[str, ast.Module] = {}
    skipped: list[str] = []
    for path in iter_python_files(root):
        rel = path.relative_to(root).as_posix()
        tree = _parse_file(path)
        if tree is None:
            skipped.append(rel)
            continue
        trees[rel] = tree

    resolver = _Resolver(trees)
    graph: dict[str, GraphNode] = {
        rel: GraphNode(
            imports=[],
            imported_by=[],
            imported_by_lines={},
            is_test=is_test_file(rel),
            is_entry_point=is_entry_point_file(rel, trees[rel]),
            is_dead_code=False,
        )
        for rel in trees
    }
    for rel, tree in trees.items():
        targets_with_lines = _imports_for_with_lines(tree, rel, resolver)
        targets = sorted(targets_with_lines)
        graph[rel]["imports"] = targets
        for target, lines in targets_with_lines.items():
            graph[target]["imported_by"].append(rel)
            graph[target]["imported_by_lines"][rel] = lines
    dynamic_targets = _dynamic_import_targets(trees)
    for rel, node in graph.items():
        node["imported_by"].sort()
        stem = PurePosixPath(rel).stem
        is_init = PurePosixPath(rel).name == "__init__.py"
        is_dynamic = any(stem in target or rel in target for target in dynamic_targets)
        node["is_dead_code"] = (
            not node["is_entry_point"]
            and not node["is_test"]
            and len(node["imported_by"]) == 0
            and not is_init
            and not is_dynamic
        )
    return graph, sorted(skipped)


def build_import_graph(repo_path: str | Path) -> dict[str, GraphNode]:
    """Map each local Python file to ``{imports, imported_by, is_test}``.

    Only imports that resolve to files inside the repo are tracked, so stdlib and
    third-party packages (os, sys, numpy, ...) are ignored. Handles ``import x``,
    ``from x import y`` and relative imports. Files with syntax errors are skipped.
    """
    graph, _skipped = build_import_graph_detailed(repo_path)
    return graph