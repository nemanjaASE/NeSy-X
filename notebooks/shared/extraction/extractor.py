"""Asking the language model for the symptoms of one text; the pipeline and the benchmark use the same request."""

from __future__ import annotations

from .. import ollama
from ..files import sha256_bytes
from .answers import messages, parse_answer, system_prompt

# The context holds the instructions, a long text and the answer. Temperature 0 and a fixed seed make answers repeatable.
OPTIONS = {"temperature": 0.0, "top_p": 1.0, "seed": 42, "num_predict": 1500, "num_ctx": 4096}


def extract_symptoms(text: str, model: dict, *, prompt: str) -> dict:
    """Return the present and absent symptoms that the model finds in the text.

    ``model`` is the description returned by ``ollama.describe`` and ``prompt``
    one of ``PROMPTS``. An answer that cannot be read has ``usable`` set to False
    and two empty lists, which do not mean that the patient has no symptoms.
    """
    reply = ollama.chat(model["name"], messages(text, prompt=prompt), options=OPTIONS,
                        disable_thinking=model["has_thinking_mode"])
    lists = parse_answer(reply["text"])
    return {**(lists or {"present": [], "absent": []}), "usable": lists is not None, "cut_off": reply["cut_off"],
            "seconds": round(reply["seconds"], 3), "text": reply["text"]}


def prompt_sha256(prompt: str) -> str:
    """Return the fingerprint of one version of the instructions."""
    return sha256_bytes(system_prompt(prompt).encode("utf-8"))
