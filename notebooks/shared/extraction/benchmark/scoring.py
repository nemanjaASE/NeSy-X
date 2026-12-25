"""Comparison of extracted with expected symptoms.

A finding is a symptom together with its polarity: *fever, present* and *fever,
absent* are different findings. All rules are the same for every model and case.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping

# Raised when the rules below change, so that saved comparisons show which rules they used.
SCORING_VERSION = 2

QUALIFIERS = re.compile(
    r"^(?:(?:very|severe|terrible|bad|intense|extreme|splitting|strong|slight|mild|constant|persistent|sharp|generalized)\s+)+")
# "fever (39.2°C)", "fever of 39.2°C": the name without the note or the measured value.
NOTE = re.compile(r"\s*\([^()]*\)")
MEASURED = re.compile(r"(?<=\w)\s+(?:of\s+)?\d+(?:[.,]\d+)?\s*°?\s*(?:c|f|bpm)?$")
_PART = (r"(?:(?:upper|lower)\s+)?(?:fingers?|hands?|arms?|legs?|foot|feet|toes?|calf|calves|thighs?|knees?|shoulders?|"
         r"elbows?|wrists?|ankles?|hips?|limbs?|extremity|extremities|chest|abdomen|neck|back|face|scalp)")
PLACE_BEFORE = re.compile(rf"^(?:{_PART}|facial|abdominal|pedal)\s+(?=\w)")
PLACE_AFTER = re.compile(rf"^(?P<name>.+?)\s+(?:of|on|in)\s+(?:the\s+)?(?P<place>{_PART}(?:(?:,\s*|\s+and\s+){_PART})*)$")
NAMES_A_PLACE = re.compile(rf"\b(?:{_PART}|abdominal|facial|nasal|joint)\b")
# Symptoms of SYMP that would otherwise be read as a general symptom with a body part.
SEPARATE_SYMPTOMS = frozenset({"ankle rash", "elbow pain", "facial tremor", "hand weakness", "limb weakness", "neck weakness"})


class Terms:
    """The accepted wordings of every expected symptom."""

    def __init__(self, accepted: Mapping[str, Iterable[str]]):
        self._concepts: dict[str, set[str]] = {}
        for concept, wordings in accepted.items():
            for wording in (concept, *wordings):
                self._concepts.setdefault(_singular(_clean(wording)), set()).add(concept)

    def resolve(self, term: str, expected: Iterable[str]) -> str:
        """Return the expected symptom that ``term`` stands for, otherwise the term's own concept or wording.

        The wording is tried first as given, then without a note, a measured
        value or a qualifier (*severe headache* → *headache*), and last without
        a body part (*paresthesia of fingers* → *paresthesia*). A body part is
        left out only when the expected symptom does not name a place itself.
        """
        expected, term = set(expected), _clean(term)
        forms = _forms(term)
        for form in forms:
            if form in expected:
                return form
            matching = self._concepts.get(_singular(form), set()) & expected
            if matching:
                return min(matching)
        if not any(form in SEPARATE_SYMPTOMS or _singular(form) in self._concepts for form in forms):
            for form in map(_without_place, forms):
                matching = {c for c in self._concepts.get(_singular(form), set()) & expected if not NAMES_A_PLACE.search(c)}
                if matching:
                    return min(matching)
        for form in forms:
            concepts = self._concepts.get(_singular(form), set())
            if concepts:
                return form if form in concepts else min(concepts)
        return term


def score_case(case: Mapping, answer: Mapping, terms: Terms) -> dict:
    """Score one answer against one case.

    ``f1`` covers all findings of the case. A case without expected findings
    scores 1 when nothing was extracted and 0 otherwise. The ``optional``
    symptoms of the case are left out: extracting them as present neither
    raises nor lowers the score.
    """
    expected = {p: set(case[p]) for p in ("present", "absent")}
    optional = set(case.get("optional", ()))
    scored = {"present": [t for t in answer["present"] if terms.resolve(t, expected["present"]) in expected["present"]
                          or terms.resolve(t, optional) not in optional],
              "absent": answer["absent"]}
    found = {p: {terms.resolve(t, case[p]) for t in scored[p]} for p in expected}
    correct = {p: found[p] & expected[p] for p in expected}
    total = sum(len(found[p]) + len(expected[p]) for p in expected)
    return {
        "id": case["id"], "group": case["group"], "usable": answer["usable"], "seconds": answer["seconds"],
        "f1": 2 * sum(len(correct[p]) for p in expected) / total if total else 1.0,
        **{f"{p}_{name}": sorted(values) for p in expected for name, values in (
            ("correct", correct[p]), ("missed", expected[p] - found[p]), ("extra", found[p] - expected[p]))},
        # A denied symptom reported as present, or the reverse: the error with the worst consequences.
        "reversed": sorted({c for p, other in (("present", "absent"), ("absent", "present")) for t in answer[p]
                            for c in [terms.resolve(t, case[other])] if c in expected[other] and c not in found[other]}),
    }


def score_run(cases: list[dict], run: Mapping, terms: Terms) -> list[dict]:
    """Score every case of a run; raises ValueError when the run does not cover exactly these cases."""
    answers = {answer["id"]: answer for answer in run["answers"]}
    if set(answers) != {case["id"] for case in cases} or len(answers) != len(run["answers"]):
        raise ValueError(f"The run of {run['model']['name']} does not cover exactly the cases of this part.")
    return [score_case(case, answers[case["id"]], terms) for case in cases]


def summarise(scores: list[dict]) -> dict:
    """Summarise the scores of one run. Shares without a denominator are None."""
    count = lambda key: sum(len(score[key]) for score in scores)
    groups = {}
    for score in scores:
        groups.setdefault(score["group"], []).append(score["f1"])
    result = {"cases": len(scores), "f1": _mean([s["f1"] for s in scores]),
              "groups": {group: _mean(values) for group, values in groups.items()}}
    for p in ("present", "absent"):
        correct, missed, extra = (count(f"{p}_{k}") for k in ("correct", "missed", "extra"))
        result[p] = {"expected": correct + missed, "correct": correct, "extra": extra,
                     "found": correct / (correct + missed) if correct + missed else None,
                     "precision": correct / (correct + extra) if correct + extra else None}
    return {**result, "reversed": count("reversed"), "unusable": sum(not s["usable"] for s in scores),
            "seconds_per_case": _mean([s["seconds"] for s in scores])}


def _clean(term: str) -> str:
    return re.sub(r"\s+", " ", term.lower().replace("’", "'")).strip(" .,;")


def _forms(term: str) -> list[str]:
    """The term as given, without a note or measured value, without a qualifier, and with the body part first."""
    plain = MEASURED.sub("", NOTE.sub("", term)).strip() or term
    forms = [term, plain, QUALIFIERS.sub("", plain)]
    after = PLACE_AFTER.match(forms[-1])
    if after:  # weakness of arms → arm weakness
        place = {"feet": "foot", "calves": "calf"}.get(after["place"], _singular(after["place"]))
        forms.append(f"{place} {after['name']}")
    return list(dict.fromkeys(forms))


def _without_place(term: str) -> str:
    after = PLACE_AFTER.match(term)
    return after["name"] if after else PLACE_BEFORE.sub("", term)


def _singular(term: str) -> str:
    return term[:-1] if term.endswith("s") and not term.endswith("ss") else term


def _mean(values: list[float]) -> float:
    return sum(values) / len(values)
