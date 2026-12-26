"""Scoring of the saved texts with the checks of the pipeline.

The checks are the same ones that send a text back for correction in notebook 05, with
one addition: every disease of the knowledge graph is recognised, not only the diseases
ranked for the case. An invented disease is therefore found even when no disease was
suggested.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from ..checks import find_problems
from ..generation import parse_answer

SCORING_VERSION = "1"
# first: the first text passed; corrected: a later text passed; failed: no text passed.
OUTCOMES = ("first", "corrected", "failed")
# Kind of problem -> the words by which its message in ``checks`` is recognised.
PROBLEM_KINDS = {
    "unusable": ("not a JSON object", "missing or empty"),
    "status": ("must state the status",),
    "leading": ("section 'summary' must name",),
    "ruled_out": ("must mention the ruled-out disease",),
    "question": ("must begin with the first question",),
    "added": ("are not in the input",),
    "reversed": ("the wrong way round",),
    "numbers": ("scores or percentages",),
    "rating": ("must not rate the reasons",),
    "internal": ("internal terms",),
}


def score_case(case: Mapping, record: Mapping, diseases: Iterable[str]) -> dict:
    """Outcome of one case, with the problems of the first and of the final text."""
    vocabulary = {*case["vocabulary"], *diseases}
    first = _problems(parse_answer(record["answers"][0]), case["brief"], vocabulary)
    final = _problems(record["text"], case["brief"], vocabulary)
    return {
        "id": case["id"], "status": case["status"],
        "outcome": "failed" if final else "corrected" if first else "first",
        "attempts": len(record["answers"]), "seconds": record["seconds"],
        "first_problems": first, "final_problems": final,
        "first_kinds": _kinds(first), "final_kinds": _kinds(final),
    }


def score_run(cases: list[dict], run: Mapping, diseases: Iterable[str]) -> list[dict]:
    """Score every case; raises ValueError when the run does not cover exactly these cases."""
    records, diseases = {record["id"]: record for record in run["texts"]}, set(diseases)
    if len(records) != len(run["texts"]) or set(records) != {case["id"] for case in cases}:
        raise ValueError(f"The run {run['run_id']} does not cover exactly these cases.")
    return [score_case(case, records[case["id"]], diseases) for case in cases]


def _problems(text: Mapping | None, brief: Mapping, vocabulary: set[str]) -> list[str]:
    return ["The answer is not a JSON object."] if text is None else find_problems(text, brief, vocabulary)


def _kinds(problems: Iterable[str]) -> list[str]:
    return sorted({next(kind for kind, words in PROBLEM_KINDS.items() if any(w in problem for w in words))
                   for problem in problems})
