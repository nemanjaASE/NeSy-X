"""Check that the text written by the LLM stays within the brief.

The checks find names and facts that can be compared automatically: a missing
section, a changed status, a disease or symptom that is not in the brief, and
important points that are left out, and a possible misunderstanding told the wrong
way round. They do not judge whether the text is well
written or whether every sentence is true.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping

SECTIONS = ("summary", "why_this_result", "reliability", "alternatives", "next_steps")
_NUMBER = re.compile(r"\d+\.\d+|\d+\s*%")
_INTERNAL_TERMS = re.compile(
    r"\b(threshold|mapping|similarity|knowledge graph|[a-z]+_[a-z_]+)\b", re.IGNORECASE)
_RATING = re.compile(r"\b(?:high|medium|low|minor)[- ](?:importance|severity|priority)\b", re.IGNORECASE)


def build_vocabulary(inference: Mapping) -> set[str]:
    """Every disease and symptom name in the inference result, in lower case."""
    names = {*inference["inputs"]["present_symptoms"], *inference["inputs"]["absent_symptoms"]}
    for disease in [*inference["included"], *inference["excluded"]]:
        names |= {disease["disease"], *disease["matched_symptoms"], *disease["missing_symptoms"]}
    return {name.lower() for name in names}


def find_problems(text: Mapping, brief: Mapping, vocabulary: Iterable[str]) -> list[str]:
    """Problems in the text, phrased so that they can be returned to the LLM; an empty list means it passed."""
    missing = [name for name in SECTIONS if not isinstance(text.get(name), str) or not text[name].strip()]
    if missing:
        return ["These sections are missing or empty: " + ", ".join(missing) + "."]
    problems = []
    if not _mentions(text["reliability"], brief["status"]):
        problems.append(f"The section 'reliability' must state the status '{brief['status']}'.")
    unnamed = [d["disease"] for d in brief["leading_diseases"] if not _mentions(text["summary"], d["disease"])]
    if unnamed:
        problems.append("The section 'summary' must name: " + ", ".join(unnamed) + ".")
    whole = "\n".join(text[name] for name in SECTIONS)
    forgotten = [d["disease"] for d in brief["ruled_out_diseases"] if not _mentions(whole, d["disease"])]
    if forgotten:
        problems.append("The text must mention the ruled-out disease: " + ", ".join(forgotten) + ".")
    if brief["questions"] and brief["questions"][0]["ask_about"]:
        first = brief["questions"][0]["ask_about"]
        if not any(_mentions(text["next_steps"], symptom) for symptom in first):
            problems.append("The section 'next_steps' must begin with the first question, about: "
                            + ", ".join(first) + ".")
    pattern = _names_pattern(vocabulary)
    if pattern:
        allowed = _names(pattern, json.dumps(brief, ensure_ascii=False))
        foreign = sorted(_names(pattern, whole) - allowed)
        if foreign:
            problems.append("These names are not in the input and must be removed: " + ", ".join(foreign) + ".")
    if _NUMBER.search(whole):
        problems.append("The text must not contain scores or percentages.")
    for item in brief["possible_misunderstandings"]:
        if _reversed(whole, item["patient_said"], item["system_understood"]):
            problems.append(f"The misunderstanding is told the wrong way round: the patient said "
                            f"'{item['patient_said']}' and the system understood '{item['system_understood']}'.")
    if _RATING.search(whole):
        problems.append("The text must not rate the reasons (high, medium or low importance).")
    internal = sorted({term.lower() for term in _INTERNAL_TERMS.findall(whole)})
    if internal:
        problems.append("The text must not use internal terms: " + ", ".join(internal) + ".")
    return problems


def _mentions(text: str, name: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(name)}(?!\w)", text, re.IGNORECASE) is not None


def _reversed(text: str, said: str, understood: str) -> bool:
    """Whether a sentence says that the system's reading was misunderstood as the patient's words."""
    said, understood = re.escape(said), re.escape(understood)
    return re.search(rf"(?<!\w){understood}(?!\w)(?:(?!{said})[^.])*?\b(?:mis)?(?:understood|interpreted|read|taken|mistaken)"
                     rf"\s+(?:as|for|to\s+mean)\W+(?:\w+\W+){{0,3}}?{said}(?!\w)", text, re.IGNORECASE) is not None


def _names_pattern(vocabulary: Iterable[str]) -> re.Pattern | None:
    """Match any name, preferring the longest, so 'yellow fever' is not read as the symptom 'fever'."""
    ordered = sorted(vocabulary, key=lambda name: (-len(name), name))
    return re.compile(r"(?<!\w)(" + "|".join(map(re.escape, ordered)) + r")(?!\w)", re.IGNORECASE) if ordered else None


def _names(pattern: re.Pattern, text: str) -> set[str]:
    return {match.lower() for match in pattern.findall(text)}
