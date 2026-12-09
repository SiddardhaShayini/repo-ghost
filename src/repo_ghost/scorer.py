"""Ghost Score: how risky a file is to touch, delete or ignore."""

from __future__ import annotations

import ast
import io
import tokenize
import warnings
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

GHOST_THRESHOLD = 70
RISKY_THRESHOLD = 40


@dataclass(frozen=True)
class GhostScore:
    """Result of scoring one file."""

    score: int  # 0-100
    risk_level: str  # "GHOST", "RISKY" or "SAFE"
    reason_tags: tuple[str, ...]


@dataclass(frozen=True)
class SourceMetrics:
    """Size and documentation metrics for a source file."""

    lines_of_code: int  # non-blank lines
    comment_ratio: float  # comment + docstring lines / non-blank lines


def _number(info: Mapping[str, Any], key: str) -> float:
    """Read a numeric field, treating missing/invalid values as 0."""
    value = info.get(key)
    if value is None:
        return 0.0
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def risk_level_for(score: int) -> str:
    """Map a score to "GHOST" (>=70), "RISKY" (>=40) or "SAFE"."""
    if score >= GHOST_THRESHOLD:
        return "GHOST"
    if score >= RISKY_THRESHOLD:
        return "RISKY"
    return "SAFE"


def calculate_ghost_score(file_info: Mapping[str, Any]) -> GhostScore:
    """Score a file from 0 to 100.

    Expected keys (missing ones count as 0): ``commit_count``,
    ``days_since_last_change``, ``num_dependents`` (or ``imported_by`` list),
    ``lines_of_code``, ``comment_ratio``, ``num_authors``.
    """
    if "num_dependents" in file_info:
        dependents = _number(file_info, "num_dependents")
    else:
        imported_by = file_info.get("imported_by") or []
        dependents = float(len(imported_by)) if isinstance(imported_by, (list, tuple, set)) else 0.0

    commit_count = _number(file_info, "commit_count")
    days = _number(file_info, "days_since_last_change")
    loc = _number(file_info, "lines_of_code")
    comment_ratio = _number(file_info, "comment_ratio")
    func_class_count = _number(file_info, "func_class_count") or _number(file_info, "num_definitions")
    has_docstring = bool(file_info.get("has_docstring", file_info.get("has_module_docstring", False)))
    is_entry_point = bool(file_info.get("is_entry_point", False))
    is_central = bool(file_info.get("is_central", file_info.get("is_central_file", False)))

    score = 0
    tags: list[str] = []

    # Dependents - THE MOST IMPORTANT SIGNAL (linear up to 50)
    score_dependents = min(50, int(dependents * 2))
    score += score_dependents
    if dependents >= 3:
        tags.append("many-dependents")

    if dependents >= 20 and loc > 200:
        score += 5
        tags.append("core-type-file")

    # Central file
    if is_central:
        score += 15
        tags.append("central-file")

    # Size
    if loc > 800:
        score += 20
        tags.append("big-file")
    elif loc > 300:
        score += 10
        tags.append("big-file")

    # Docs
    if loc > 0:
        if not has_docstring and comment_ratio < 0.05:
            score += 20
            tags.append("no-docs")
        elif not has_docstring:
            score += 10
            tags.append("no-docs")

    # Complexity
    if func_class_count > 20:
        score += 15
        tags.append("complex")
    elif func_class_count > 10:
        score += 5
        tags.append("complex")

    # Churn
    if commit_count >= 15:
        score += 15
        tags.append("high-churn")
    elif commit_count >= 5:
        score += 5
        tags.append("high-churn")

    # Old but used
    if days > 180 and dependents >= 3:
        score += 10
        tags.append("old-but-used")

    # Entry point discount - ONLY if dependents == 0
    if is_entry_point and dependents == 0:
        score = max(0, score - 20)
        tags.append("entry-point")

    score = min(100, score)
    return GhostScore(score=score, risk_level=risk_level_for(score), reason_tags=tuple(tags))


def _docstring_lines(source: str) -> set[int]:
    """Line numbers covered by module/class/function docstrings."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            tree = ast.parse(source)
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            return set()
    lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if (
                isinstance(first, ast.Expr)
                and isinstance(first.value, ast.Constant)
                and isinstance(first.value.value, str)
            ):
                end = first.end_lineno or first.lineno
                lines.update(range(first.lineno, end + 1))
    return lines


def measure_source_text(source: str) -> SourceMetrics:
    """Compute lines of code and comment ratio for Python source text."""
    lines = source.splitlines()
    non_blank = {i for i, line in enumerate(lines, start=1) if line.strip()}
    if not non_blank:
        return SourceMetrics(lines_of_code=0, comment_ratio=0.0)

    comment_lines: set[int] = set()
    try:
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type == tokenize.COMMENT:
                comment_lines.add(token.start[0])
    except (tokenize.TokenError, IndentationError, SyntaxError):
        comment_lines |= {i for i, line in enumerate(lines, start=1) if line.lstrip().startswith("#")}
    comment_lines |= _docstring_lines(source)

    ratio = len(comment_lines & non_blank) / len(non_blank)
    return SourceMetrics(lines_of_code=len(non_blank), comment_ratio=round(ratio, 4))


def measure_source(path: str | Path) -> SourceMetrics:
    """Read a Python file (respecting its encoding cookie) and measure it."""
    try:
        with tokenize.open(Path(path)) as handle:
            source = handle.read()
    except (OSError, SyntaxError, UnicodeDecodeError):
        return SourceMetrics(lines_of_code=0, comment_ratio=0.0)
    return measure_source_text(source)