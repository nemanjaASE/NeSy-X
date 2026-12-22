"""Summaries of evaluated UQM benchmark cases.

Every summary uses the case weights, so every disease counts equally within a
scenario. Shares are ``None`` when their denominator is empty.

A tie or a missing answer is visible in the inference result, so the UQM never
marks it Reliable by construction. How well the checks work is therefore
measured on the cases with a single leading disease (:func:`single_leader`).
"""

from __future__ import annotations

from ..assessment import STATUSES
from ..checks import CHECKS, REASON_CHECK
from ..reasons import BLOCKING_SEVERITIES
from .cases import ABSENT_VARIANTS, COMPLETENESS, WORDINGS
from .runner import ANSWERS

ALL_CHECKS = frozenset(check.id for check in CHECKS)
RANKING_CHECKS = frozenset({"lead", "evidence_amount"})


def single_leader(records: list[dict]) -> list[dict]:
    """The cases in which one disease leads alone; only here can the checks change the status."""
    return [r for r in records if r["answer"] == "correct" or (r["answer"] == "wrong" and len(r["leading"]) == 1)]


def separation(records: list[dict]) -> dict:
    """How well the status 'Reliable' separates correct answers from the rest."""
    reliable = [r for r in records if r["status"] == "reliable"]
    other = [r for r in records if r["status"] != "reliable"]
    correct = [r for r in records if r["answer"] == "correct"]
    not_correct = [r for r in records if r["answer"] != "correct"]
    return {
        "cases": len(records), "weight": _weight(records),
        "incorrect_cases": len(not_correct),
        "incorrect_reliable_cases": sum(r["status"] == "reliable" for r in not_correct),
        "correct": _share(correct, records),
        "reliable_share": _share(reliable, records),
        "correct_when_reliable": _share([r for r in reliable if r["answer"] == "correct"], reliable),
        "correct_when_not_reliable": _share([r for r in other if r["answer"] == "correct"], other),
        "not_correct_flagged": _share([r for r in not_correct if r["status"] != "reliable"], not_correct),
        "correct_kept_reliable": _share([r for r in correct if r["status"] == "reliable"], correct),
    }


def status_summary(records: list[dict]) -> list[dict]:
    """For every status: its share of cases and the answers behind it."""
    rows = []
    for status in STATUSES:
        group = [r for r in records if r["status"] == status]
        rows.append({"status": status, "weight": _weight(group), "share": _share(group, records),
                     **{answer: _share([r for r in group if r["answer"] == answer], group) for answer in ANSWERS}})
    return rows


def scenario_summary(records: list[dict]) -> list[dict]:
    """For every combination of wording, completeness and absent symptom: the share of cases with a single
    leading disease, and :func:`separation` among them."""
    rows = []
    for wording in WORDINGS:
        for completeness in COMPLETENESS:
            for absent in ABSENT_VARIANTS:
                scenario = (wording, completeness, absent)
                group = [r for r in records if (r["wording"], r["completeness"], r["absent_variant"]) == scenario]
                if group:
                    leader = single_leader(group)
                    rows.append({"wording": wording, "completeness": completeness, "absent_variant": absent,
                                 "diseases": len({r["target_uri"] for r in group}),
                                 "single_leader_share": _share(leader, group), **separation(leader)})
    return rows


def check_summary(records: list[dict]) -> list[dict]:
    """For every check, among cases with a single leading disease: how often it flags, and how often the
    answer is correct when it flags or passes."""
    records, rows = single_leader(records), []
    for check in CHECKS:
        flagged = [r for r in records if r["checks"][check.id] == "flagged"]
        passed = [r for r in records if r["checks"][check.id] == "passed"]
        rows.append({
            "check": check.id, "flagged_cases": len(flagged), "flagged_share": _share(flagged, records),
            "correct_when_flagged": _share([r for r in flagged if r["answer"] == "correct"], flagged),
            "correct_when_passed": _share([r for r in passed if r["answer"] == "correct"], passed),
        })
    return rows


def contribution_summary(records: list[dict]) -> list[dict]:
    """:func:`separation` among cases with a single leading disease when only some checks are used.

    The status is decided again from the recorded reasons of the checks in use:
    Reliable when none of them is High or Medium. ``checks`` lists the checks in use.
    """
    leader = single_leader(records)
    variants = [("all", None, ALL_CHECKS), ("none", None, frozenset()), ("ranking_only", None, RANKING_CHECKS)]
    variants += [("without", check.id, ALL_CHECKS - {check.id}) for check in CHECKS]
    return [{"variant": variant, "check": check, "checks": sorted(used),
             **separation([{**r, "status": _status_with(r, used)} for r in leader])}
            for variant, check, used in variants]


def _status_with(record: dict, used: frozenset[str]) -> str:
    """The status of a single-leader case when only the checks in ``used`` can add reasons."""
    blocking = any(severity in BLOCKING_SEVERITIES and REASON_CHECK[reason] in used
                   for reason, severity in record["reasons"])
    return "uncertain" if blocking else "reliable"


def mapping_summary(records: list[dict]) -> list[dict]:
    """Share of expressions not recognised or read as another concept, per wording (not weighted)."""
    rows = []
    for wording in WORDINGS:
        group = [r for r in records if r["wording"] == wording]
        expressions = sum(r["mapping"]["expressions"] for r in group)
        rows.append({
            "wording": wording, "expressions": expressions,
            "abstained": _fraction(sum(r["mapping"]["abstained"] for r in group), expressions),
            "misread": _fraction(sum(r["mapping"]["misread"] for r in group), expressions),
        })
    return rows


def summarise(records: list[dict]) -> dict:
    """All summaries shown by notebook 01 and saved with the results."""
    leader = single_leader(records)
    return {"overall": separation(records),
            "single_leader": {"share": _share(leader, records), **separation(leader)},
            "statuses": status_summary(records), "scenarios": scenario_summary(records),
            "checks": check_summary(records), "contributions": contribution_summary(records),
            "mapping": mapping_summary(records)}


def _weight(records: list[dict]) -> float:
    return sum(r["weight"] for r in records)


def _share(part: list[dict], whole: list[dict]) -> float | None:
    """Weighted share of ``part`` in ``whole``."""
    return _fraction(_weight(part), _weight(whole))


def _fraction(numerator: float, denominator: float) -> float | None:
    return numerator / denominator if denominator else None
