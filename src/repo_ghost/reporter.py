"""Render scored files into a WHY.md Markdown report."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import TypedDict

from repo_ghost.git_miner import MAX_COMMITS_PER_FILE, Commit, extract_issue_refs, parse_git_date

MAX_LISTED_DEPENDENTS = 5
_MD_SPECIAL = re.compile(r"([\\`*_\[\]<>|])")


class ScoredFile(TypedDict):
    """Everything the reporter needs to know about one scored file."""

    path: str
    score: int
    risk_level: str
    reason_tags: list[str]
    imported_by: list[str]
    num_dependents: int
    commit_count: int
    num_authors: int
    lines_of_code: int
    last_change: str | None  # ISO date of the last change, if known


def md_escape(text: str) -> str:
    """Escape Markdown characters so paths like ``__init__.py`` render literally."""
    return _MD_SPECIAL.sub(r"\\\1", text)


def format_date(iso: str | None) -> str:
    """Format an ISO date as YYYY-MM-DD, or "unknown"."""
    parsed = parse_git_date(iso)
    return parsed.date().isoformat() if parsed else "unknown"


def _sentence(text: str) -> str:
    """Collapse whitespace and make sure the text ends with punctuation."""
    cleaned = " ".join(text.split())
    if not cleaned:
        return ""
    return cleaned if cleaned[-1] in ".!?" else f"{cleaned}."


def _issues(commits: Sequence[Commit]) -> list[str]:
    """Unique issue refs across all commits, newest first."""
    refs: list[str] = []
    for commit in commits:
        for ref in extract_issue_refs(commit["message"] or commit["subject"]):
            if ref not in refs:
                refs.append(ref)
    return refs


def _why_it_exists(commits: Sequence[Commit], shallow: bool = False) -> str:
    """The WHY IT EXISTS paragraph."""
    if not commits:
        return (
            "No git history found for this file (it may be new, uncommitted, or outside "
            "the cloned history). Related issues: None found"
        )
    newest, oldest = commits[0], commits[-1]
    first_label = "First added on"
    if shallow:
        first_label = "First seen in the cloned history on"
    elif len(commits) >= MAX_COMMITS_PER_FILE:
        first_label = f"First seen (within the last {MAX_COMMITS_PER_FILE} commits) on"
    message = _sentence(newest["subject"]) or "(empty commit message)."
    refs = _issues(commits)
    issue_text = ", ".join(refs) if refs else "None found"
    return (
        f"{first_label} {format_date(oldest['date'])} by {oldest['author']}. "
        f"Last changed on {format_date(newest['date'])}. {message} Related issues: {issue_text}"
    )


def _what_breaks(imported_by: Sequence[str]) -> list[str]:
    """The WHAT BREAKS IF YOU DELETE IT bullets."""
    count = len(imported_by)
    if imported_by:
        shown = ", ".join(md_escape(p) for p in imported_by[:MAX_LISTED_DEPENDENTS])
        extra = count - MAX_LISTED_DEPENDENTS
        if extra > 0:
            shown += f" and {extra} more"
        first = f"- Imported by: {shown}"
    else:
        first = "- Imported by: nothing inside this repo (entry point, script, or possibly dead code)"
    noun = "file" if count == 1 else "files"
    return [first, f"- Total dependents: {count} {noun}"]


def _safe_to_touch(risk_level: str, commits: Sequence[Commit]) -> str:
    """The SAFE TO TOUCH? answer."""
    if risk_level == "GHOST":
        recent = [f'"{" ".join(c["subject"].split()) or "(empty message)"}"' for c in commits[:3]]
        changes = "; ".join(recent) if recent else "none recorded"
        return f"No. High risk. Last 3 changes: {changes}. Review carefully."
    if risk_level == "RISKY":
        return "Careful. Check dependents first."
    return "Yes. Low dependents, recently updated."


def _sort_key(item: ScoredFile) -> tuple[int, int, str]:
    return (-item["score"], -item["num_dependents"], item["path"])


def generate_why_md(
    scored_files: Sequence[ScoredFile],
    repo_name: str,
    git_data: Mapping[str, Sequence[Commit]],
    top: int | None = None,
    generated_on: str | None = None,
    shallow: bool = False,
) -> str:
    """Build the full WHY.md Markdown text.

    Args:
        scored_files: Scored files (any order; sorted here by score descending).
        repo_name: Name shown in the title.
        git_data: Map of file path -> commits, newest first.
        top: Only include the top N files (all if None).
        generated_on: Override the generation timestamp (useful in tests).
        shallow: True for shallow clones, so "first added" dates are labelled honestly.
    """
    ordered = sorted(scored_files, key=_sort_key)
    if top is not None:
        ordered = ordered[:top]
    stamp = generated_on or datetime.now().strftime("%Y-%m-%d %H:%M")

    lines: list[str] = [
        f"# Repo Ghost Report for {repo_name}",
        "",
        f"Generated on {stamp}",
        "",
        f"Top {len(ordered)} riskiest files. Sorted by Ghost Score descending.",
        "",
    ]
    if not ordered:
        lines.append("_No files to report._")
        return "\n".join(lines) + "\n"

    lines += ["| File | Score | Risk | Dependents | Last Change |", "|---|---|---|---|---|"]
    for item in ordered:
        path_cell = item["path"].replace("|", "\\|")
        lines.append(
            f"| `{path_cell}` | {item['score']} | {item['risk_level']} | "
            f"{item['num_dependents']} | {format_date(item['last_change'])} |"
        )
    lines += ["", "---", ""]

    for item in ordered:
        commits = list(git_data.get(item["path"], []))
        signals = ", ".join(item["reason_tags"]) if item["reason_tags"] else "none"
        lines += [
            f"## {md_escape(item['path'])} — GHOST SCORE: {item['score']}/100 [{item['risk_level']}]",
            "",
            "**WHY IT EXISTS:**",
            _why_it_exists(commits, shallow),
            "",
            "**WHAT BREAKS IF YOU DELETE IT:**",
            *_what_breaks(item["imported_by"]),
            "",
            "**SAFE TO TOUCH?**",
            f"- {_safe_to_touch(item['risk_level'], commits)}",
            "",
            f"**SIGNALS:** {signals}",
            "",
            "---",
            "",
        ]
    return "\n".join(lines).rstrip("-\n ") + "\n"