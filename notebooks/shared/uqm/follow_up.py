"""Follow-up questions: which symptoms to ask about to confirm or change the result."""

from __future__ import annotations

from collections.abc import Mapping

from .context import CaseContext, profile


def suggest_follow_up(ctx: CaseContext, reasons: list[dict], status: str) -> list[dict]:
    """Questions whose answers could confirm the leader or separate close alternatives, most important first."""
    limit = ctx.policy["max_follow_up_symptoms"]
    questions = _confirm_absent(reasons)
    if status == "cannot_distinguish":
        questions += _separate_tied(ctx.leading[:limit], ctx.reported_symptoms, limit)
    elif status == "uncertain":
        questions += _support_leader(ctx, limit)
        if any(reason["id"] == "small_lead" for reason in reasons):
            questions += _point_to_runner_ups(ctx, limit)
    return questions


def _confirm_absent(reasons: list[dict]) -> list[dict]:
    """Re-ask absent symptoms whose uncertain reading ruled out a disease that would lead."""
    return [{"type": "confirm_absent", "ask_about": reason["evidence"]["uncertain_readings"],
             "why": f"If this symptom is in fact present, {reason['evidence']['excluded_disease']} would rank first."}
            for reason in reasons
            if reason["id"] == "exclusion_changes_leader" and reason["evidence"]["uncertain_readings"]]


def _separate_tied(group: list[Mapping], reported: set[str], limit: int) -> list[dict]:
    """Symptoms that separate the tied diseases, or a note that their profiles are identical."""
    suggestions = _distinguishing(group, reported, limit)
    if suggestions:
        return suggestions
    if all(profile(disease) == profile(group[0]) for disease in group):
        return [{"type": "knowledge_limit", "ask_about": [],
                 "why": "The tied diseases have identical symptom lists in the knowledge graph; "
                        "no further symptom can distinguish them."}]
    return []


def _support_leader(ctx: CaseContext, limit: int) -> list[dict]:
    """Unreported symptoms of the leading disease."""
    leader = ctx.leading[0]
    missing = sorted(set(leader["missing_symptoms"]) - ctx.reported_symptoms)
    if not missing:
        return []
    return [{"type": "support_leader", "ask_about": missing[:limit],
             "why": f"These symptoms of {leader['disease']} were not reported."}]


def _point_to_runner_ups(ctx: CaseContext, limit: int) -> list[dict]:
    """Symptoms that only one of the closest runner-ups has (the leader's own are already asked about)."""
    if not ctx.following:
        return []
    leader = ctx.leading[0]
    runner_ups = [d for d in ctx.following if d["rank_best"] == ctx.following[0]["rank_best"]]
    return [item for item in _distinguishing([leader, *runner_ups[:limit - 1]], ctx.reported_symptoms, limit)
            if item["disease"] != leader["disease"]]


def _distinguishing(diseases: list[Mapping], reported: set[str], limit: int) -> list[dict]:
    """Unreported symptoms that only one of the given diseases has."""
    suggestions = []
    for disease in diseases:
        others = set().union(*(profile(d) for d in diseases if d is not disease))
        own = sorted(profile(disease) - others - reported)
        if own:
            suggestions.append({"type": "distinguish", "disease": disease["disease"], "ask_about": own[:limit],
                                "why": f"Only {disease['disease']} has these symptoms among "
                                       + ", ".join(d["disease"] for d in diseases) + "."})
    return suggestions
