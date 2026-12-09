"""Render scored files into a WHY.md Markdown report."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any, TypedDict

from repo_ghost.content_miner import FileContentInfo
from repo_ghost.git_miner import MAX_COMMITS_PER_FILE, Commit, extract_issue_refs, parse_git_date

MAX_LISTED_DEPENDENTS = 5
_MD_SPECIAL = re.compile(r"([\\`*_\[\]<>|])")


class ScoredFile(TypedDict, total=False):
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
    is_entry_point: bool
    is_dead_code: bool
    why_source: str  # "git" or "inferred"
    content_info: FileContentInfo | None
    owner: str
    ai_why: str | None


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


def _inferred_why(item: ScoredFile) -> str:
    """Infer WHY IT EXISTS from docstrings, README, and public definitions."""
    info = item.get("content_info")
    imported_by = item.get("imported_by") or []
    parts: list[str] = []

    if info and info.module_docstring:
        parts.append(_sentence(info.module_docstring))
    elif info and info.class_names:
        cls_preview = ", ".join(info.class_names[:3])
        parts.append(f"Defines {cls_preview} classes.")
    elif info and info.function_names:
        fn_preview = ", ".join(f"{fn}()" for fn in info.function_names[:3])
        parts.append(f"Provides {fn_preview} functions.")
    elif info and info.top_comments:
        parts.append(_sentence(info.top_comments[0]))
    else:
        parts.append(f"Python module `{item['path']}`.")

    if imported_by:
        users = ", ".join(f"`{p}`" for p in imported_by[:2])
        parts.append(f"Used by {users}.")

    if info and info.readme_snippet:
        parts.append(f"README note: {_sentence(info.readme_snippet)}")

    pub_funcs = [f for f in (info.function_names if info else ()) if not f.startswith("_")]
    parts.append(
        f"(Inferred from code, git history was squashed — {len(pub_funcs)} public functions)"
    )
    return " ".join(parts)


def _why_it_exists(
    item: ScoredFile,
    commits: Sequence[Commit],
    shallow: bool = False,
    shared_subjects: set[str] | None = None,
) -> str:
    """The WHY IT EXISTS paragraph."""
    commit_count = item.get("commit_count", len(commits))
    if commit_count <= 3:
        return _inferred_why(item)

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
    raw_subject = " ".join(newest["subject"].split())
    if shared_subjects and raw_subject in shared_subjects:
        short_subj = raw_subject[:60] + ("..." if len(raw_subject) > 60 else "")
        message = f"Part of: {short_subj}"
    else:
        message = _sentence(newest["subject"]) or "(empty commit message)."
    refs = _issues(commits)
    issue_text = ", ".join(refs) if refs else "None found"
    return (
        f"{first_label} {format_date(oldest['date'])} by {oldest['author']}. "
        f"Last changed on {format_date(newest['date'])}. {message} Related issues: {issue_text}"
    )


def _what_it_does(info: FileContentInfo | None) -> str:
    """Summarize top 3 classes and functions from ``content_miner``."""
    if not info:
        return "No AST definitions extracted."
    segments: list[str] = []
    if info.class_names:
        segments.append(f"Classes: {', '.join(info.class_names[:3])}")
    if info.function_names:
        segments.append(f"Functions: {', '.join(f'{fn}()' for fn in info.function_names[:3])}")
    if not segments:
        return "Module-level script or configuration (no classes or functions)."
    return ". ".join(segments) + "."


def _owner_for(commits: Sequence[Commit], commit_count: int) -> str:
    """Return the most frequent author, or Unknown if squashed."""
    if commit_count <= 1 or not commits:
        return "Unknown (squashed history)"
    counts = Counter(c["author"] for c in commits if c.get("author"))
    if not counts:
        return "Unknown (squashed history)"
    return counts.most_common(1)[0][0]


def _what_breaks(item: ScoredFile) -> list[str]:
    """The WHAT BREAKS IF YOU DELETE IT bullets."""
    imported_by = item["imported_by"]
    count = len(imported_by)
    if imported_by:
        shown = ", ".join(f"`{p}`" for p in imported_by[:MAX_LISTED_DEPENDENTS])
        extra = count - MAX_LISTED_DEPENDENTS
        if extra > 0:
            shown += f" and {extra} more"
        first = f"- Imported by: {shown}"
    elif item.get("is_entry_point"):
        first = "- Imported by: nothing (entry point - run directly, not imported)"
    elif item.get("is_dead_code"):
        first = "- ⚠️ POSSIBLE DEAD CODE: nothing imports this file and it is not an entry point"
    else:
        first = "- Imported by: nothing inside this repo"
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


def _sort_key(item: ScoredFile) -> tuple[int, int, int, str]:
    risk_rank = 0 if item["risk_level"] == "GHOST" else 1
    return (risk_rank, -item["num_dependents"], -item["score"], item["path"])


def generate_why_md(
    scored_files: Sequence[ScoredFile],
    repo_name: str,
    git_data: Mapping[str, Sequence[Commit]],
    top: int | None = None,
    generated_on: str | None = None,
    shallow: bool = False,
    ai_footer: str = "Template mode (no AI)",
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

    subject_counts: Counter[str] = Counter()
    for item in ordered:
        commits = git_data.get(item["path"], [])
        if commits:
            subj = " ".join(commits[0]["subject"].split())
            if subj:
                subject_counts[subj] += 1
    shared_subjects = {subj for subj, cnt in subject_counts.items() if cnt >= 5}
    if shared_subjects:
        lines.append("**Shared commits across multiple files:**")
        for subj in sorted(shared_subjects):
            lines.append(f"- `{subj}` ({subject_counts[subj]} files)")
        lines.append("")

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
        dead_badge = " ⚠️ POSSIBLE DEAD CODE" if item.get("is_dead_code") else ""
        owner = item.get("owner") or _owner_for(commits, item.get("commit_count", len(commits)))
        ai_why = item.get("ai_why")
        why_heading = "**WHY IT EXISTS (AI):**" if ai_why else "**WHY IT EXISTS:**"
        why_body = ai_why if ai_why else _why_it_exists(item, commits, shallow, shared_subjects)
        lines += [
            f"## `{item['path']}` — GHOST SCORE: {item['score']}/100 [{item['risk_level']}]{dead_badge}",
            "",
            why_heading,
            why_body,
            "",
            "**WHAT IT ACTUALLY DOES (from code):**",
            _what_it_does(item.get("content_info")),
            "",
            "**WHAT BREAKS IF YOU DELETE IT:**",
            *_what_breaks(item),
            "",
            "**SAFE TO TOUCH?**",
            f"- {_safe_to_touch(item['risk_level'], commits)}",
            "",
            f"**OWNER:** {owner}",
            f"**SIGNALS:** {signals}",
            "",
            "---",
            "",
        ]
    return "\n".join(lines).rstrip("-\n ") + f"\n\n---\n\n{ai_footer}\n"