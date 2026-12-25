"""The request sent to the language model and the reading of its answer."""

from __future__ import annotations

import json
import re
from pathlib import Path

PROMPTS_DIR = Path(__file__).with_name("prompts")
# Every version: the file with its rules and whether it has solved examples. The number in the name is their count.
PROMPTS = {
    "thesis-10": ("thesis.md", True),
    "thesis-0": ("thesis.md", False),
    "extended-12": ("extended.md", True),
    "revised-10": ("revised.md", True),
    "revised-0": ("revised.md", False),
}


def system_prompt(name: str) -> str:
    """Return one version of the extraction instructions, listed in ``PROMPTS``.

    ``thesis-10`` is the thesis prompt, unchanged, and ``extended-12`` adds one rule
    and two examples to it. ``revised-10`` has the same ten examples as the thesis.
    """
    if name not in PROMPTS:
        raise ValueError(f"The prompt must be one of {tuple(PROMPTS)}.")
    file, with_examples = PROMPTS[name]
    thesis = (PROMPTS_DIR / "thesis.md").read_text(encoding="utf-8")
    before, rest = thesis.split("EXAMPLES:\n\n")
    examples, after = rest.split("OUTPUT REQUIREMENTS:")
    if file == "thesis.md":
        return thesis if with_examples else f"{before}OUTPUT REQUIREMENTS:{after}"
    text = (PROMPTS_DIR / file).read_text(encoding="utf-8")
    if file == "revised.md" and with_examples:
        return f"{text}\nEXAMPLES\n\n{examples.strip()}\n"
    return text


def messages(text: str, *, prompt: str) -> list[dict]:
    """Return the chat messages for one patient's text."""
    return [{"role": "system", "content": system_prompt(prompt)}, {"role": "user", "content": text}]


def parse_answer(answer: str) -> dict | None:
    """Return ``{"present": [...], "absent": [...]}`` from the model's answer, or None if it is not usable.

    Text around the JSON object is ignored. The answer is unusable when there is
    no valid JSON object or when a list is missing or contains something other
    than text.
    """
    found = re.search(r"\{.*\}", answer, re.DOTALL)
    if not found:
        return None
    try:
        value = json.loads(found.group())
    except json.JSONDecodeError:
        return None
    lists = {key: value.get(key) for key in ("present", "absent")}
    if not all(isinstance(terms, list) and all(isinstance(term, str) for term in terms) for terms in lists.values()):
        return None
    return lists
