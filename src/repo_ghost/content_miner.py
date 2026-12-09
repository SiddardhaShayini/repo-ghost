"""Extract code structure, docstrings, comments, and README context for files."""

from __future__ import annotations

import ast
import tokenize
import warnings
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FileContentInfo:
    """Extracted content metadata for one Python file."""

    module_docstring: str | None
    class_names: tuple[str, ...]
    class_docstrings: tuple[tuple[str, str], ...]
    function_names: tuple[str, ...]
    function_docstrings: tuple[tuple[str, str], ...]
    num_definitions: int
    top_comments: tuple[str, ...]
    readme_snippet: str | None


def _first_line(text: str | None) -> str | None:
    """Return the first non-empty line of a docstring, stripped."""
    if not text:
        return None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped
    return None


def read_readme_lines(repo_path: str | Path) -> list[str]:
    """Read README.md (or readme.md) lines from ``repo_path`` if present."""
    root = Path(repo_path)
    for name in ("README.md", "readme.md", "README.rst", "README.txt"):
        candidate = root / name
        if candidate.is_file():
            try:
                return candidate.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                return []
    return []


def find_readme_snippet(readme_lines: list[str], rel_path: str) -> str | None:
    """Return a 2-line snippet from README if it mentions ``rel_path`` or its filename."""
    if not readme_lines:
        return None
    filename = Path(rel_path).name
    stem = Path(rel_path).stem
    needles = [rel_path]
    if filename and filename != "__init__.py":
        needles.append(filename)
    elif stem and stem != "__init__":
        needles.append(stem)

    for idx, line in enumerate(readme_lines):
        if any(needle in line for needle in needles):
            snippet_lines = [line.strip()]
            if idx + 1 < len(readme_lines) and readme_lines[idx + 1].strip():
                snippet_lines.append(readme_lines[idx + 1].strip())
            return " ".join(snippet_lines)
    return None


def _extract_top_comments(source: str, max_lines: int = 30) -> tuple[str, ...]:
    """Read comments from the first ``max_lines`` lines of ``source``."""
    comments: list[str] = []
    for line in source.splitlines()[:max_lines]:
        stripped = line.strip()
        if stripped.startswith("#"):
            text = stripped.lstrip("#").strip()
            if text and not text.startswith("!"):
                comments.append(text)
    return tuple(comments)


def mine_file_content(
    file_path: str | Path,
    rel_path: str = "",
    readme_lines: list[str] | None = None,
) -> FileContentInfo:
    """Parse a Python file with ``ast`` and extract docstrings, definitions, and comments."""
    try:
        with tokenize.open(Path(file_path)) as handle:
            source = handle.read()
    except (OSError, SyntaxError, UnicodeDecodeError):
        return FileContentInfo(
            module_docstring=None,
            class_names=(),
            class_docstrings=(),
            function_names=(),
            function_docstrings=(),
            num_definitions=0,
            top_comments=(),
            readme_snippet=find_readme_snippet(readme_lines or [], rel_path) if rel_path else None,
        )

    top_comments = _extract_top_comments(source)
    readme_snippet = find_readme_snippet(readme_lines or [], rel_path) if rel_path else None

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            tree = ast.parse(source, filename=str(file_path))
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            return FileContentInfo(
                module_docstring=None,
                class_names=(),
                class_docstrings=(),
                function_names=(),
                function_docstrings=(),
                num_definitions=0,
                top_comments=top_comments,
                readme_snippet=readme_snippet,
            )

    module_doc = _first_line(ast.get_docstring(tree))
    class_names: list[str] = []
    class_docs: list[tuple[str, str]] = []
    func_names: list[str] = []
    func_docs: list[tuple[str, str]] = []
    num_defs = 0

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            num_defs += 1
            class_names.append(node.name)
            if len(class_docs) < 5:
                doc = _first_line(ast.get_docstring(node))
                if doc:
                    class_docs.append((node.name, doc))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            num_defs += 1
            is_dunder = node.name.startswith("__") and node.name.endswith("__")
            if (not is_dunder or node.name == "__init__") and node.name not in func_names and len(func_names) < 5:
                func_names.append(node.name)
            if len(func_docs) < 5:
                doc = _first_line(ast.get_docstring(node))
                if doc:
                    func_docs.append((node.name, doc))

    return FileContentInfo(
        module_docstring=module_doc,
        class_names=tuple(class_names),
        class_docstrings=tuple(class_docs),
        function_names=tuple(func_names),
        function_docstrings=tuple(func_docs),
        num_definitions=num_defs,
        top_comments=top_comments,
        readme_snippet=readme_snippet,
    )
