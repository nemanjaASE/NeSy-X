"""Would another reading of an uncertain finding change the leading disease?

An unrecognised or uncertainly read finding matters only if its reading could
change the answer. The diseases of the inference result are re-scored under
every other reading of the finding: no concept (for an accepted finding) or
each other candidate stored in the mapping trace. Only diseases listed in the
inference result can be re-scored; a disease that matched fewer than
``min_match`` symptoms is not listed and cannot be considered.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace

from ..inference.scoring import scores_tied
from .context import CaseContext, profile


@dataclass(frozen=True)
class LeaderChange:
    """The disease that would lead instead (None: no disease would be suggested) and the reading causing it."""

    new_leader: str | None
    reading: str | None = None

    def outcome(self) -> str:
        return f"{self.new_leader} would rank first" if self.new_leader else "no disease would be suggested"


@dataclass(frozen=True)
class ReadingEffect:
    """Severity of an uncertain reading, the sentence explaining it and its evidence."""

    severity: str
    explanation: str
    evidence: dict


def rescore(ctx: CaseContext, *, add_present: Iterable[str] = (), remove_present: Iterable[str] = (),
            add_absent: Iterable[str] = (), remove_absent: Iterable[str] = ()) -> LeaderChange | None:
    """Re-score after changing readings (symptom labels); None when the single leader stays the same."""
    weights = ctx.symptom_weights or {}
    add_present, remove_present = set(add_present) - {None}, set(remove_present) - {None}
    add_absent, remove_absent = set(add_absent) - {None}, set(remove_absent) - {None}
    scored = []
    for disease in ctx.inference["included"] + ctx.inference["excluded"]:
        still_blocked = set(disease.get("blocking_symptoms", [])) - remove_absent
        if still_blocked or add_absent & profile(disease):
            continue
        lost = remove_present & set(disease["matched_symptoms"])
        gained = add_present & set(disease["missing_symptoms"])
        if disease["match_count"] - len(lost) + len(gained) < ctx.min_match:
            continue
        total = disease["total_score"] - _weight_sum(weights, lost) + _weight_sum(weights, gained)
        scored.append((total / math.sqrt(disease["total_symptom_count"]), disease))
    if not scored:
        return LeaderChange(new_leader=None)
    best = max(score for score, _ in scored)
    leaders = [disease for score, disease in scored if scores_tied(score, best)]
    if [d["uri"] for d in leaders] == [ctx.leader["uri"]]:
        return None
    return LeaderChange(new_leader=next(d["disease"] for d in leaders if d["uri"] != ctx.leader["uri"]))


def find_leader_change(ctx: CaseContext, match: Mapping) -> LeaderChange | None:
    """The first other reading of one finding that changes the leader, or None if no reading does."""
    accepted = match["decision"] == "accepted"
    current = match["mapped_symptom"] if accepted and not _reported_elsewhere(ctx, match) else None
    readings = [None] if current is not None else []
    readings += [c["label"] for c in match["candidates"] if not accepted or c["label"] != match["mapped_symptom"]]
    for reading in readings:
        if match["kind"] == "present":
            change = rescore(ctx, remove_present=[current], add_present=[reading])
        else:
            change = rescore(ctx, remove_absent=[current], add_absent=[reading])
        if change is not None:
            return replace(change, reading=reading)
    return None


def reading_effect(ctx: CaseContext, match: Mapping) -> ReadingEffect:
    """Medium when another reading could change the leader, Low when none could.

    Without a single leader or without symptom weights the effect cannot be
    tested and the reading stays Medium.
    """
    if ctx.leader is None or ctx.symptom_weights is None:
        return ReadingEffect("medium", "", {"could_change_leader": None})
    change = find_leader_change(ctx, match)
    if change is None:
        return ReadingEffect("low", " No other reading would change the leading disease.",
                             {"could_change_leader": False})
    if change.reading is None:
        explanation = f" Without this reading, {change.outcome()}."
    else:
        explanation = f" Read as '{change.reading}', {change.outcome()}."
    return ReadingEffect("medium", explanation, {"could_change_leader": True, "alternative_reading": change.reading,
                                                 "new_leader": change.new_leader})


def change_if_recognised_together(ctx: CaseContext, unrecognised: list[Mapping]) -> LeaderChange | None:
    """Whether reading all unrecognised findings as their closest concepts at once changes the leader."""
    if ctx.leader is None or ctx.symptom_weights is None:
        return None
    return rescore(ctx,
                   add_present=[m["mapped_symptom"] for m in unrecognised if m["kind"] == "present"],
                   add_absent=[m["mapped_symptom"] for m in unrecognised if m["kind"] == "absent"])


def _reported_elsewhere(ctx: CaseContext, match: Mapping) -> bool:
    """Whether another accepted finding of the same polarity reports the same concept."""
    return sum(other["mapped_symptom"] == match["mapped_symptom"] and other["kind"] == match["kind"]
               for other in ctx.accepted) > 1


def _weight_sum(weights: Mapping, symptoms: Iterable[str]) -> float:
    return sum(weights.get(symptom) or 0.0 for symptom in symptoms)
