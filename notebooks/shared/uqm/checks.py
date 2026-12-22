"""The seven UQM checks. Each returns a list of reasons, or None when it cannot be evaluated.

Whether any disease was suggested, and whether several share the top score, is
read directly from the inference result when the status is decided
(:func:`shared.uqm.assessment.decide_status`); those are not checks.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from .context import CaseContext
from .reasons import make_reason
from .sensitivity import change_if_recognised_together, reading_effect


@dataclass(frozen=True)
class Check:
    """A named check: what it verifies and the function that runs it."""

    id: str
    description: str
    run: Callable[[CaseContext], list[dict] | None]


def check_recognition(ctx: CaseContext) -> list[dict]:
    """Every reported finding was mapped to a concept; unrecognised ones are also tested together."""
    unrecognised = ctx.unrecognised()
    reasons = []
    for match in unrecognised:
        effect = reading_effect(ctx, match)
        reasons.append(make_reason(
            "unrecognised_symptom", effect.severity,
            f"'{match['input_symptom']}' ({match['kind']}) was not recognised and was not used in the ranking."
            + effect.explanation,
            input_symptom=match["input_symptom"], kind=match["kind"], best_candidate=match["mapped_symptom"],
            similarity=match["similarity"], applied_threshold=match["applied_threshold"], **effect.evidence))
    # Findings that cannot change the leader one at a time may still change it together.
    if len(unrecognised) > 1 and all(reason["severity"] == "low" for reason in reasons):
        change = change_if_recognised_together(ctx, unrecognised)
        if change is not None:
            names = [match["input_symptom"] for match in unrecognised]
            reasons.append(make_reason(
                "unrecognised_together", "medium",
                f"{len(names)} reported symptoms were not recognised; read together as their closest concepts, "
                f"{change.outcome()}.",
                symptoms=names, new_leader=change.new_leader))
    return reasons


def check_mapping_confidence(ctx: CaseContext) -> list[dict]:
    """Every accepted mapping is clearly above its threshold and clearly ahead of the next candidate."""
    reasons = []
    for match in ctx.accepted:
        problems = ctx.problems(match)
        if not problems:
            continue
        effect = reading_effect(ctx, match)
        reasons.append(make_reason(
            "uncertain_mapping", effect.severity,
            f"'{match['input_symptom']}' ({match['kind']}) was read as '{match['mapped_symptom']}', but "
            + " and ".join(problems) + "." + effect.explanation,
            input_symptom=match["input_symptom"], kind=match["kind"], mapped_symptom=match["mapped_symptom"],
            similarity=match["similarity"], applied_threshold=match["applied_threshold"],
            mapping_margin=match.get("mapping_margin"),
            runner_up=match["candidates"][1]["label"] if len(match["candidates"]) > 1 else None, **effect.evidence))
    return reasons


def check_polarity_conflicts(ctx: CaseContext) -> list[dict]:
    """No concept was accepted as both present and absent."""
    conflicts = ctx.trace.get("conflicting_uris", [])
    if not conflicts:
        return []
    labels = sorted({m["mapped_symptom"] for m in ctx.accepted if m["mapped_uri"] in conflicts})
    return [make_reason("polarity_conflict", "high",
                        "The same symptom was reported both present and absent: " + ", ".join(labels) + ".",
                        symptoms=labels)]


def check_lead(ctx: CaseContext) -> list[dict] | None:
    """The single leader is clearly ahead of the next disease; not checked without a single leader."""
    if ctx.leader is None:
        return None
    first = ctx.leader["normalized_score"]
    second = ctx.following[0]["normalized_score"] if ctx.following else 0.0
    lead = (first - second) / first if first > 0 else 0.0
    if lead >= ctx.thresholds["small_relative_lead"]:
        return []
    next_diseases = [d["disease"] for d in ctx.following if d["rank_best"] == ctx.following[0]["rank_best"]]
    return [make_reason("small_lead", "medium",
                        f"The leading disease is only {lead:.0%} ahead of the next ({first:.2f} vs {second:.2f}).",
                        score_first=first, score_second=second, relative_lead=lead, next_diseases=next_diseases)]


def check_evidence_amount(ctx: CaseContext) -> list[dict] | None:
    """The leading disease matches enough reported symptoms; not checked without a leader."""
    if not ctx.leading:
        return None
    matched = ctx.leading[0]["match_count"]
    if matched >= ctx.thresholds["few_matched_symptoms"]:
        return []
    return [make_reason("little_evidence", "medium",
                        f"The leading disease is supported by only {matched} matching symptoms.",
                        matched_symptoms=ctx.leading[0]["matched_symptoms"])]


def check_exclusions(ctx: CaseContext) -> list[dict]:
    """No disease that scores higher than the leader was ruled out by an uncertainly read absent symptom.

    An exclusion by a confidently read absent symptom is justified and is not a reason.
    """
    top = ctx.leading[0]["normalized_score"] if ctx.leading else 0.0
    outcome = "would rank above the current leader" if ctx.leading else "would otherwise be suggested"
    reasons = []
    for disease in ctx.inference["excluded"]:
        if disease["normalized_score"] <= top:
            continue
        uncertain = [m for m in ctx.accepted
                     if m["kind"] == "absent" and m["mapped_symptom"] in disease["blocking_symptoms"]
                     and ctx.problems(m)]
        if not uncertain:
            continue
        readings = ", ".join(f"'{m['input_symptom']}' → '{m['mapped_symptom']}'" for m in uncertain)
        message = (f"{disease['disease']} ({disease['normalized_score']:.2f}) {outcome}, "
                   f"but was ruled out by an uncertain reading of an absent symptom: {readings}.")
        reasons.append(make_reason("exclusion_changes_leader", "high", message,
                                   excluded_disease=disease["disease"], excluded_score=disease["normalized_score"],
                                   leader_score=top, blocking_symptoms=disease["blocking_symptoms"],
                                   uncertain_readings=[m["input_symptom"] for m in uncertain]))
    return reasons


def check_explained_symptoms(ctx: CaseContext) -> list[dict] | None:
    """Every reported present symptom belongs to the leading disease; not checked without a leader.

    Unexplained symptoms linked to no disease in the knowledge graph are named
    separately, because they cannot affect any ranking. Without the link counts
    ``linked_to_no_disease`` is None.
    """
    if not ctx.leading:
        return None
    explained = set().union(*(d["matched_symptoms"] for d in ctx.leading))
    unexplained = [s for s in ctx.present_symptoms if s not in explained]
    if not unexplained:
        return []
    message = (f"{len(unexplained)} of {len(ctx.present_symptoms)} reported symptoms are not part of the "
               "leading disease: " + ", ".join(unexplained) + ".")
    counts, unlinked = ctx.symptom_disease_counts, None
    if counts is not None:
        uris = {m["mapped_symptom"]: m["mapped_uri"] for m in ctx.accepted if m["kind"] == "present"}
        unlinked = [s for s in unexplained if counts.get(uris.get(s)) == 0]
        if unlinked:
            message += (" Linked to no disease in the knowledge graph, so they cannot affect the ranking: "
                        + ", ".join(unlinked) + ".")
    return [make_reason("unexplained_symptoms", "low", message, symptoms=unexplained,
                        linked_to_no_disease=unlinked)]


CHECKS = (
    Check("recognition", "Every reported symptom was recognised.", check_recognition),
    Check("mapping_confidence", "Every recognised symptom was read with a clear margin.", check_mapping_confidence),
    Check("polarity_conflicts", "No symptom was reported both present and absent.", check_polarity_conflicts),
    Check("lead", "The leading disease is clearly ahead of the next one.", check_lead),
    Check("evidence_amount", "The leading disease is supported by enough matching symptoms.", check_evidence_amount),
    Check("exclusions", "No uncertainly ruled-out disease would outrank the leader.", check_exclusions),
    Check("explained_symptoms", "The leading disease explains every reported symptom.", check_explained_symptoms),
)

# The check that adds each reason.
REASON_CHECK = {
    "unrecognised_symptom": "recognition", "unrecognised_together": "recognition",
    "uncertain_mapping": "mapping_confidence", "polarity_conflict": "polarity_conflicts",
    "small_lead": "lead", "little_evidence": "evidence_amount",
    "exclusion_changes_leader": "exclusions", "unexplained_symptoms": "explained_symptoms",
}
