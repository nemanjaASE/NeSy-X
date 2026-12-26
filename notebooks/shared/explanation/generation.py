"""Ask the LLM for the explanation, return its mistakes to it, and build the saved document."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Mapping
from datetime import datetime, timezone
from pathlib import Path

from ..files import sha256_bytes
from .checks import SECTIONS, find_problems

SCHEMA_VERSION = "case-explanation-v1"
PROMPT_VERSION = "explanation-prompt-v4"
PROMPT_PATH = Path(__file__).resolve().with_name("prompt.md")


def load_prompt() -> str:
    """The system prompt."""
    return PROMPT_PATH.read_text(encoding="utf-8")


def prompt_sha256() -> str:
    """Fingerprint of the current text of the system prompt."""
    return sha256_bytes(load_prompt().encode("utf-8"))


def write_explanation(complete: Callable[[list[dict]], str], brief: Mapping, vocabulary: Iterable[str], *,
                      max_attempts: int = 3) -> dict:
    """Let the LLM write the text; when a check fails, name the problems and ask again.

    Returns ``{"text", "problems", "attempts"}``. When no attempt passes, the text
    with the fewest problems is returned together with them; it is never repaired.
    Errors of the model connection are not caught.
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1.")
    vocabulary = set(vocabulary)
    messages = [{"role": "system", "content": load_prompt()},
                {"role": "user", "content": json.dumps(brief, ensure_ascii=False, indent=2)}]
    best = None
    for attempt in range(1, max_attempts + 1):
        answer = complete(messages)
        text = parse_answer(answer)
        problems = ["The answer is not a JSON object."] if text is None else find_problems(text, brief, vocabulary)
        if best is None or len(problems) < len(best["problems"]) or (best["text"] is None and text is not None):
            best = {"text": text and {name: text.get(name) for name in SECTIONS}, "problems": problems}
        if not problems:
            break
        messages += [{"role": "assistant", "content": answer},
                     {"role": "user", "content": "Correct these problems and return the complete JSON object again:\n- "
                                                 + "\n- ".join(problems)}]
    return {**best, "attempts": attempt}


def build_document(result: Mapping, written: Mapping, *, provider: str, model: str, sources: Mapping) -> dict:
    """The saved explanation: conclusions copied from the UQM result, and the text of the LLM."""
    return {
        "schema_version": SCHEMA_VERSION, "case_id": result["case_id"],
        "created_at": datetime.now(timezone.utc).isoformat(), "sources": dict(sources),
        "model": {"provider": provider, "name": model, "prompt_version": PROMPT_VERSION,
                  "prompt_sha256": prompt_sha256()},
        "from_uqm": {key: result[key] for key in ("status", "status_label", "leading", "alternatives", "reasons",
                                                  "follow_up")},
        "text": written["text"],
        "verification": {"passed": not written["problems"], "problems": list(written["problems"]),
                         "attempts": written["attempts"]},
    }


def parse_answer(answer: str) -> dict | None:
    """The JSON object in the answer, also when the model adds text around it."""
    start, end = answer.find("{"), answer.rfind("}")
    try:
        value = json.loads(answer[start:end + 1]) if start >= 0 else None
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None
