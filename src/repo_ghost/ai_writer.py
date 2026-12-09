"""Local AI WHY writer using Ollama (stdlib-only) or optional Hugging Face CPU pipeline."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from collections.abc import Mapping
from typing import Any

OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "qwen2.5:0.5b"
DEFAULT_HF_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"

PROMPT_TEMPLATE = (
    "Write ONE paragraph, exactly 2 sentences, max 40 words. No lists, no headings, "
    "no 'The Python file'. Start directly with what it does. Example good: 'Stores core "
    "memory schemas like MemoryStatus and EventType. Every other module imports these types, "
    "so changing a field here breaks engine.py and 23 scripts.' Example bad: 'This file "
    "exists because...'\n\n"
    "File: {file_path}\n"
    "Classes: {classes}\n"
    "Functions: {functions}\n"
    "Docstring: {docstring}\n"
    "Imported by {dependents} files.\n\n"
    "WHY in 2 sentences:"
)


def build_prompt(file_info: Mapping[str, Any]) -> str:
    """Format the exact prompt template from ``file_info``."""
    return PROMPT_TEMPLATE.format(
        file_path=file_info.get("file_path", ""),
        classes=file_info.get("classes", file_info.get("funcs", "none")),
        functions=file_info.get("functions", file_info.get("funcs", "none")),
        docstring=file_info.get("docstring", "none"),
        dependents=file_info.get("dependents", 0),
    )


def clean_ai_output(text: str, file_path: str = "") -> str | None:
    """Clean AI output to at most 2 concise sentences, or return None."""
    cleaned = text.strip()
    for prefix in ("WHY in 2 sentences:", "WHY:", "The Python file", "This file exists", "The file"):
        if cleaned.lower().startswith(prefix.lower()):
            cleaned = cleaned[len(prefix):].strip(" :,-")

    for marker in ("\n1.", " 1.", "1."):
        idx = cleaned.find(marker)
        if idx != -1:
            cleaned = cleaned[:idx].strip()

    if not cleaned:
        return None

    sentences = [s.strip().rstrip(".") for s in cleaned.split(". ") if s.strip()]
    is_entry = (
        file_path.startswith("scripts/")
        or file_path.endswith("/main.py")
        or file_path.endswith("/cli.py")
        or file_path in {"main.py", "cli.py"}
    )
    if not is_entry:
        sentences = [s for s in sentences if "main entry point" not in s.lower()]

    if not sentences:
        return None

    sentences = sentences[:2]
    result = ". ".join(sentences) + "."

    if len(result) > 350:
        if len(sentences) == 2 and len(sentences[0]) + 1 <= 350:
            result = sentences[0] + "."
        else:
            return None

    if len(result) < 20:
        return None
    return result


def generate_with_hf(file_info: Mapping[str, Any], model: str = DEFAULT_HF_MODEL) -> str | None:
    """Generate WHY using Hugging Face transformers on CPU (lazy import)."""
    try:
        from transformers import pipeline  # type: ignore[import-not-found]
    except Exception:
        return None

    prompt = build_prompt(file_info)
    try:
        generator = pipeline("text-generation", model=model, device=-1)
        outputs = generator(prompt, max_new_tokens=120, do_sample=False)
        if not outputs or not isinstance(outputs, list):
            return None
        generated = outputs[0].get("generated_text", "")
        if generated.startswith(prompt):
            generated = generated[len(prompt):]
        return clean_ai_output(generated)
    except Exception:
        return None


class AIWriter:
    """Write WHY explanations using a local Ollama or Hugging Face model."""

    def __init__(
        self,
        backend: str = "ollama",
        model: str | None = None,
        timeout: int = 15,
    ) -> None:
        self.backend = backend
        if model is None:
            self.model = DEFAULT_HF_MODEL if backend == "hf" else DEFAULT_OLLAMA_MODEL
        else:
            self.model = model
        self.timeout = timeout

    def is_available(self) -> bool:
        """Check if Ollama is running via GET /api/tags; never crash."""
        if self.backend == "hf":
            try:
                import transformers  # type: ignore[import-not-found]  # noqa: F401
                return True
            except Exception:
                return False
        url = f"{OLLAMA_BASE_URL}/api/tags"
        req = urllib.request.Request(url, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=min(self.timeout, 5)) as resp:
                return resp.status == 200
        except Exception:
            return False

    def generate_why(self, file_info: Mapping[str, Any]) -> str | None:
        """Return AI-written WHY in 2-3 sentences, or None on failure."""
        if self.backend == "hf":
            return generate_with_hf(file_info, model=self.model)

        prompt = build_prompt(file_info)
        payload = json.dumps(
            {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 80,
                    "stop": ["\n\n", "\n1.", "\n2.", "1.", "2."],
                },
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{OLLAMA_BASE_URL}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            data = json.loads(body)
            return clean_ai_output(str(data.get("response", "")), str(file_info.get("file_path", "")))
        except Exception:
            return None
