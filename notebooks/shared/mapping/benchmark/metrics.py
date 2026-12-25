"""Compute reference-URI agreement and acceptance metrics from stored scores."""

from __future__ import annotations

import math
from copy import deepcopy
from typing import Any, cast

from .candidates import validate_prediction
from .inputs import validate_threshold
from .protocol import GROUPS, LLM_GROUP, SCORED
from .types import (
    BenchmarkCase,
    EvaluationRecord,
    MetricStats,
    Prediction,
    ScoringResult,
)


def ratio(
    numerator: int | float, denominator: int | float
) -> float | None:
    """Return numerator / denominator, or None when the denominator is zero."""
    return numerator / denominator if denominator else None


def new_stats() -> MetricStats:
    """Return a fresh set of zero-valued evaluation counters."""
    return cast(
        MetricStats,
        dict.fromkeys(
            (
                "total",
                "accepted",
                "pending_review",
                "evaluated",
                "map_cases",
                "reject_cases",
                "accepted_evaluated",
                "correct_top1",
                "correct_accepted",
                "correct_rejections",
                "false_acceptances_on_reject",
                "similarity_sum",
            ),
            0,
        ),
    )


def finish_stats(stats: MetricStats) -> None:
    """Add derived metrics to an existing counter dictionary in place.

    Parameters
    ----------
    stats : dict
        Accumulated counters initialized by ``new_stats``.

    Notes
    -----
    Top-1 accuracy divides correct candidates by reference mapping cases.
    Correct mapping recall divides correct accepted mappings by mapping cases.
    Accepted precision divides correct accepted mappings by accepted evaluated
    cases, including accepted rejection references in pooled summaries.

    Acceptance rate and mean similarity include all cases, even pending ones.
    Rejection false acceptance rate uses reference rejection cases only.
    Decision accuracy counts correct accepted mappings and correct rejections
    among evaluated cases. Zero denominators produce ``None``. Return value is
    ``None``; the supplied dictionary is mutated.
    """
    stats["wrong_accepted"] = stats["accepted_evaluated"] - stats["correct_accepted"]
    stats["abstained_evaluated"] = stats["evaluated"] - stats["accepted_evaluated"]
    stats["accepted_error_rate"] = ratio(stats["wrong_accepted"], stats["accepted_evaluated"])
    stats.update(
        acceptance_rate=ratio(stats["accepted"], stats["total"]),
        mean_similarity=ratio(stats["similarity_sum"], stats["total"]),
        top1_accuracy=ratio(stats["correct_top1"], stats["map_cases"]),
        correct_mapping_recall=ratio(stats["correct_accepted"], stats["map_cases"]),
        accepted_mapping_precision=ratio(
            stats["correct_accepted"], stats["accepted_evaluated"]
        ),
        no_match_false_acceptance_rate=ratio(
            stats["false_acceptances_on_reject"], stats["reject_cases"]
        ),
        decision_accuracy=ratio(
            stats["correct_accepted"] + stats["correct_rejections"], stats["evaluated"]
        ),
    )


def score_predictions(
    cases: list[BenchmarkCase], predictions: list[Prediction], threshold: float
) -> ScoringResult:
    """Evaluate stored predictions against benchmark references.

    Parameters
    ----------
    cases : list of dict
        Validated cases containing IDs, groups, and reference annotations.
    predictions : list of dict
        One prediction per case, in the same order, containing input text,
        selected candidate label/URI, and cosine similarity.
    threshold : float
        Acceptance threshold in [-1, 1], applied with ``>=``.

    Returns
    -------
    dict
        ``summary`` contains group and pooled TOTAL metrics;
        ``summary_by_annotation_status`` contains annotation-level metrics;
        ``matches`` maps each case ID to a one-element evaluation-record list.

    Raises
    ------
    ValueError
        If the threshold is invalid, record counts or input texts disagree,
        case IDs are duplicated, or similarities are non-finite.

    Notes
    -----
    Correctness is determined by reference-URI agreement. Acceptance is
    recomputed from scores; stored ``is_match`` values are not used. Pending
    references contribute to total/acceptance counters but not correctness
    metrics. Retained candidates and margins are copied when available;
    decision fields reflect the evaluation cutoff, never a stale source cutoff.
    Inputs are not mutated and no embeddings are recomputed.
    """
    validate_threshold(threshold)
    if len(cases) != len(predictions):
        raise ValueError("Every case must have exactly one prediction.")
    extra = [LLM_GROUP] if any(c["group"] == LLM_GROUP for c in cases) else []
    summary = {g: new_stats() for g in (*GROUPS, *extra, "TOTAL")}
    by_status: dict[str, MetricStats] = {}
    matches: dict[str, list[EvaluationRecord]] = {}
    for case, prediction in zip(cases, predictions, strict=True):
        if case["id"] in matches or case["input_text"] != prediction["input_symptom"]:
            raise ValueError("Prediction order, expression, or case IDs do not match.")
        validate_prediction(prediction)
        similarity = float(prediction["similarity"])
        if not math.isfinite(similarity):
            raise ValueError("Prediction similarity must be finite.")
        status = case["annotation_status"]
        evaluated = status in SCORED
        # Recompute acceptance so saved scores can be evaluated at another threshold.
        accepted = similarity >= threshold
        expects_map = evaluated and case["expected_action"] == "map"
        expects_reject = evaluated and case["expected_action"] == "reject"
        top1 = prediction["mapped_uri"] == case["expected_uri"] if expects_map else None
        correct_accepted = expects_map and accepted and bool(top1)
        correct_rejection = expects_reject and not accepted
        matches[case["id"]] = [
            {
                "input_symptom": prediction["input_symptom"],
                "mapped_symptom": prediction["mapped_symptom"],
                "mapped_uri": prediction["mapped_uri"],
                "similarity": similarity,
                "is_match": accepted,
                "applied_threshold": float(threshold),
                "decision": "accepted" if accepted else "abstained",
                "decision_reason": "top1_at_or_above_threshold" if accepted else "top1_below_threshold",
                "outcome": ("CA" if correct_accepted else "WA" if accepted else "AB") if evaluated else None,
                **({
                    "candidates": deepcopy(prediction["candidates"]),
                    "mapping_margin": prediction["mapping_margin"],
                    "reference_rank_within_top_k": next(
                        (r["rank"] for r in prediction["candidates"] if expects_map and r["uri"] == case["expected_uri"]), None
                    ),
                } if "candidates" in prediction else {}),
                "group": case["group"],
                "annotation_status": status,
                "expected_action": case.get("expected_action"),
                "expected_uri": case.get("expected_uri"),
                "expected_label": case.get("expected_label"),
                "evaluated": evaluated,
                "top1_correct": top1,
                "decision_correct": (
                    bool(correct_accepted or correct_rejection) if evaluated else None
                ),
            }
        ]
        # Each case contributes once to its group, pooled total, and annotation status.
        targets = (
            summary[case["group"]],
            summary["TOTAL"],
            by_status.setdefault(status, new_stats()),
        )
        additions = dict(
            total=1,
            accepted=int(accepted),
            pending_review=int(not evaluated),
            evaluated=int(evaluated),
            map_cases=int(expects_map),
            reject_cases=int(expects_reject),
            accepted_evaluated=int(evaluated and accepted),
            correct_top1=int(bool(top1)),
            correct_accepted=int(correct_accepted),
            correct_rejections=int(correct_rejection),
            false_acceptances_on_reject=int(expects_reject and accepted),
            similarity_sum=similarity,
        )
        for stats in targets:
            for key, value in additions.items():
                cast(dict[str, Any], stats)[key] += value
    for stats in (*summary.values(), *by_status.values()):
        finish_stats(stats)
    return {
        "summary": summary,
        "summary_by_annotation_status": by_status,
        "matches": matches,
    }
