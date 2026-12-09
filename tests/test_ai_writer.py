"""Tests for v3 AI WHY Writer (offline, no Ollama or internet required)."""

from __future__ import annotations

import urllib.error
from unittest.mock import patch

from repo_ghost.ai_writer import AIWriter, build_prompt, clean_ai_output
from repo_ghost.reporter import ScoredFile, generate_why_md


def test_prompt_builder_contains_expected_fields() -> None:
    prompt = build_prompt(
        {
            "file_path": "src/app/models.py",
            "classes": "User, Order",
            "functions": "save()",
            "docstring": "Core data models.",
            "dependents": 4,
        }
    )
    assert "src/app/models.py" in prompt
    assert "User, Order" in prompt
    assert "save()" in prompt
    assert "Imported by 4 files." in prompt


def test_ollama_unavailable_returns_false_and_none() -> None:
    writer = AIWriter(backend="ollama", model="qwen2.5:0.5b", timeout=1)
    with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("connection refused")):
        assert writer.is_available() is False
        assert writer.generate_why({"file_path": "a.py"}) is None


def test_reporter_falls_back_to_template_when_ai_is_none() -> None:
    scored: list[ScoredFile] = [
        ScoredFile(
            path="a.py",
            score=20,
            risk_level="SAFE",
            reason_tags=["no-docs"],
            imported_by=[],
            num_dependents=0,
            commit_count=0,
            num_authors=0,
            lines_of_code=10,
            last_change=None,
            ai_why=None,
        )
    ]
    md = generate_why_md(scored, "demo", {}, generated_on="2026-12-09 12:00")
    assert "**WHY IT EXISTS:**" in md
    assert "**WHY IT EXISTS (AI):**" not in md
    assert "Template mode (no AI)" in md


def test_clean_ai_output_strips_why_prefix() -> None:
    assert clean_ai_output("  WHY: This file handles auth and sessions.  ") == "This file handles auth and sessions."
    assert clean_ai_output("This file exists: Stores schemas. Used by engine.py.\n1. Extra") == "Stores schemas. Used by engine.py."
    assert clean_ai_output("   ") is None
