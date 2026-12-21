"""Validate retained retrieval evidence and evaluate single-reference recall@k."""

from __future__ import annotations

import math
from numbers import Real
from typing import Any

from .protocol import GROUPS, SCORED


def _finite(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number.")
    return float(value)


def validate_prediction(prediction: dict, *, require_candidates: bool = False,
                        catalogue: dict[str, str] | None = None,
                        retained_count: int | None = None) -> None:
    """Check ranking, top-1 alignment, margin and recorded decision consistency.

    Legacy top-1-only records remain valid unless require_candidates is true.
    When supplied, catalogue checks every URI/label and deterministic tie order.
    No score is rounded or clipped and no missing evidence is fabricated.
    """
    score = _finite(prediction["similarity"], "Similarity")
    if not -1 - 1e-12 <= score <= 1 + 1e-12:
        raise ValueError("Cosine similarity is outside its numerical range.")
    for key in ("input_symptom", "mapped_uri", "mapped_symptom"):
        if not isinstance(prediction.get(key), str) or not prediction[key].strip():
            raise ValueError(f"Prediction {key} must be a non-empty string.")
    rich = "candidates" in prediction or "mapping_margin" in prediction
    if require_candidates or rich:
        for key in ("candidates", "mapping_margin", "applied_threshold", "is_match", "decision", "decision_reason"):
            if key not in prediction:
                raise ValueError(f"Candidate trace is missing {key}.")
    if "applied_threshold" in prediction:
        threshold = _finite(prediction["applied_threshold"], "Applied threshold")
        if not -1 <= threshold <= 1:
            raise ValueError("Applied threshold must be in [-1, 1].")
        accepted = score >= threshold
        if type(prediction.get("is_match")) is not bool or prediction["is_match"] != accepted:
            raise ValueError("Recorded decision disagrees with its applied threshold.")
        if prediction.get("decision") != ("accepted" if accepted else "abstained"):
            raise ValueError("Recorded decision label is inconsistent.")
        if prediction.get("decision_reason") != ("top1_at_or_above_threshold" if accepted else "top1_below_threshold"):
            raise ValueError("Recorded decision reason is inconsistent.")
    if not rich:
        return
    candidates = prediction["candidates"]
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("Retained candidates must be a non-empty list.")
    if retained_count is not None and len(candidates) != retained_count:
        raise ValueError("Retained candidate count disagrees with retrieval metadata.")
    seen = set()
    previous = None
    order = {uri: i for i, uri in enumerate(catalogue)} if catalogue is not None else None
    for rank, candidate in enumerate(candidates, 1):
        if not isinstance(candidate, dict) or type(candidate.get("rank")) is not int or candidate["rank"] != rank:
            raise ValueError("Candidate ranks must be consecutive integers starting at one.")
        uri, label = candidate.get("uri"), candidate.get("label")
        if not isinstance(uri, str) or not uri.strip() or not isinstance(label, str) or not label.strip():
            raise ValueError("Candidate URI and label must be non-empty strings.")
        if uri in seen:
            raise ValueError("Candidate URIs must be distinct.")
        seen.add(uri)
        value = _finite(candidate.get("similarity"), "Candidate similarity")
        if not -1 - 1e-12 <= value <= 1 + 1e-12:
            raise ValueError("Candidate cosine is outside its numerical range.")
        if catalogue is not None and catalogue.get(uri) != label:
            raise ValueError("Candidate URI/label differs from the catalogue.")
        if previous is not None:
            if value > previous["similarity"]:
                raise ValueError("Candidates must be sorted by decreasing similarity.")
            if order is not None and value == previous["similarity"] and order[uri] < order[previous["uri"]]:
                raise ValueError("Equal scores must retain catalogue order.")
        previous = candidate
    first = candidates[0]
    if (first["uri"], first["label"], first["similarity"]) != (
        prediction["mapped_uri"], prediction["mapped_symptom"], prediction["similarity"]
    ):
        raise ValueError("The first retained candidate must equal the recorded top-1.")
    margin = prediction["mapping_margin"]
    if len(candidates) == 1:
        if margin is not None:
            raise ValueError("Margin must be null when fewer than two candidates are retained.")
    elif not math.isclose(_finite(margin, "Mapping margin"), score - candidates[1]["similarity"], rel_tol=1e-10, abs_tol=1e-12):
        raise ValueError("Mapping margin disagrees with the first two scores.")


def retrieval_metrics(cases: list[dict], predictions: list[dict], catalogue_count: int,
                      *, ks: tuple[int, ...] = (1, 3, 5)) -> dict:
    """Return threshold-independent recall@k with explicit evidence coverage.

    One reference URI per mapping case makes recall@k a hit rate. NO_MATCH and
    pending references are excluded. A case is eligible only if at least
    min(k, catalogue_count) candidates were retained. Missing old evidence is
    reported as unavailable, not a retrieval failure or a zero margin.
    """
    if type(catalogue_count) is not int or catalogue_count < 1:
        raise ValueError("Catalogue count must be a positive integer.")
    if not ks or any(type(k) is not int or k < 1 for k in ks):
        raise ValueError("Retrieval cutoffs must be positive integers.")
    if len(cases) != len(predictions):
        raise ValueError("Cases and predictions must be aligned.")
    rows = []
    for group in (*GROUPS[:-1], "ALL_MAPPING"):
        pairs = [(c, p) for c, p in zip(cases, predictions, strict=True)
                 if c["annotation_status"] in SCORED and c["expected_action"] == "map"
                 and (group == "ALL_MAPPING" or c["group"] == group)]
        for k in sorted(set(ks)):
            effective = min(k, catalogue_count)
            eligible = [(c, p) for c, p in pairs if len(p.get("candidates", [])) >= effective]
            hits = sum(any(r["uri"] == c["expected_uri"] for r in p["candidates"][:effective]) for c, p in eligible)
            rows.append({"group": group, "k": k, "effective_k": effective,
                         "map_cases": len(pairs), "evaluated_cases": len(eligible),
                         "missing_candidate_cases": len(pairs) - len(eligible),
                         "correct_in_top_k": hits,
                         "recall_at_k": hits / len(eligible) if eligible else None})
    return {"metric_id": "single-reference-recall-at-k-v1", "rows": rows,
            "note": "Threshold independent; NO_MATCH excluded. Each denominator counts cases with enough retained candidates."}
