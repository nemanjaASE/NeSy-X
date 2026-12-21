"""Disease scoring rules: IC-weighted symptom matching with absent-symptom filtering.

The pipeline runs the Cypher query in ``queries/disease-inference.cyp`` (see
:mod:`shared.inference.graph`); the disease inference benchmark scores a frozen
snapshot with :func:`score_profiles`, which implements the same rules. The
snapshot export checks both against each other.

- A disease is a candidate when at least ``min_match`` of its symptoms are present.
- ``total_score`` is the sum of the IC weights of matched symptoms (missing weight = 0).
- ``normalized_score = total_score / sqrt(total_symptom_count)``.
- A disease with any symptom reported as absent has ``passed_filter = False``;
  it is still returned so that its exclusion can be explained.

Scores are rankings, not probabilities. Diseases with equal scores cannot be
distinguished by this model; :func:`annotate_ranks` makes such ties explicit.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping

# Relative tolerance for treating two normalized scores as tied.
TIE_TOLERANCE = 1e-9


def validate_min_match(value) -> int:
    """Return ``value`` if it is a positive integer; raise ValueError otherwise."""
    if type(value) is not int or value < 1:
        raise ValueError("min_match must be a positive integer.")
    return value


def score_profiles(profiles: Mapping[str, Mapping], weights: Mapping[str, float | None],
                   present: Iterable[str], absent: Iterable[str], *, min_match: int) -> list[dict]:
    """Score disease profiles with the pipeline rules, using symptom URIs.

    ``profiles`` maps a disease URI to ``{"label": str, "symptoms": [symptom URIs]}``;
    ``weights`` maps symptom URIs to IC weights (``None`` counts as 0, as
    ``coalesce(weight, 0)`` in the query). Returns candidate records sorted by
    decreasing normalized score, then by URI for a deterministic order.
    """
    min_match = validate_min_match(min_match)
    present, absent = set(present), set(absent)
    records = []
    for uri, profile in profiles.items():
        symptoms = profile["symptoms"]
        matched = sorted(s for s in symptoms if s in present)
        if len(matched) < min_match:
            continue
        total = sum(weights.get(s) or 0.0 for s in matched)
        blocking = sorted(s for s in symptoms if s in absent)
        records.append({
            "uri": uri,
            "disease": profile["label"],
            "passed_filter": not blocking,
            "blocking_symptoms": blocking,
            "matched_symptoms": matched,
            "missing_symptoms": sorted(s for s in symptoms if s not in present),
            "match_count": len(matched),
            "total_symptom_count": len(symptoms),
            "total_score": total,
            "normalized_score": total / math.sqrt(len(symptoms)),
        })
    return sorted(records, key=lambda r: (-r["normalized_score"], r["uri"]))


def scores_tied(a: float, b: float, *, tolerance: float = TIE_TOLERANCE) -> bool:
    """Return whether two scores are equal up to the relative tie tolerance."""
    return abs(a - b) <= tolerance * max(1.0, abs(a), abs(b))


def annotate_ranks(candidates: list[Mapping], *, key: str = "normalized_score",
                   identity: str = "uri", tolerance: float = TIE_TOLERANCE) -> list[dict]:
    """Add competition ranks and tie groups to candidates sorted by decreasing score.

    Each returned copy gains ``rank_best`` (1 + number of strictly higher
    scores), ``rank_worst`` (last position inside its tie group), ``tie_size``
    and ``tied_with`` (identities of the other members). The input order inside
    a tie group is kept but carries no meaning. Raises ValueError when the input
    is not sorted by decreasing score.
    """
    groups: list[list[dict]] = []
    for candidate in candidates:
        current = dict(candidate)
        if groups and scores_tied(current[key], groups[-1][0][key], tolerance=tolerance):
            groups[-1].append(current)
            continue
        if groups and current[key] > groups[-1][0][key]:
            raise ValueError("Candidates must be sorted by decreasing score.")
        groups.append([current])
    annotated, position = [], 0
    for group in groups:
        for member in group:
            member.update({
                "rank_best": position + 1,
                "rank_worst": position + len(group),
                "tie_size": len(group),
                "tied_with": [other[identity] for other in group if other is not member],
            })
            annotated.append(member)
        position += len(group)
    return annotated
