"""Group related cases and select acceptance thresholds using development data."""

from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

from ...files import json_hash, sha256_bytes
from .metrics import ratio, score_predictions
from .protocol import CRITERION, GROUPS, LLM_GROUP, SCORED
from .types import BenchmarkCase, JsonObject, Prediction
from ..matching import normalize_term


def grouped_split(
    cases: list[BenchmarkCase],
    dataset_hash: str,
    *,
    seed: int = 20260924,
    development_fraction: float = 0.7,
) -> JsonObject:
    """Partition connected reference/input groups into development and test.

    Parameters
    ----------
    cases : list of dict
        Validated cases with unique IDs, reference URIs, and input expressions.
    dataset_hash : str
        Exact dataset-file fingerprint to record in the split manifest.
    seed : int, optional
        Seed incorporated into hashes that deterministically order components.
    development_fraction : float, optional
        Target fraction of connected components allocated to development
        within each bucket. Must be strictly between zero and one.

    Returns
    -------
    dict
        Split manifest with case assignments, group counts, dataset identity,
        grouping parameters, and retrospective evaluation limitations.

    Raises
    ------
    ValueError
        If the fraction is invalid or an occupied bucket contains fewer than
        two eligible components.

    Notes
    -----
    Components connect shared reference URIs or identical normalized inputs,
    including transitive links. EXACT and unscored cases go to control, but
    their links still participate in component construction. LLM cases also go
    to control, without links, so adding them never moves another case. Eligible members
    of each component stay together. Rejection-containing components and
    mapping-only components are split in separate buckets.

    The fraction applies to components, not cases; group-level case counts
    need not follow the requested ratio. Broader clinical/semantic families
    are not independently adjudicated by this procedure.
    """
    if not 0 < development_fraction < 1:
        raise ValueError("Development fraction must be between zero and one.")
    parent = {c["id"]: c["id"] for c in cases}

    def find(x: str) -> str:
        """Find a component representative while compressing its path."""
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: str, b: str) -> None:
        """Merge two components using the smaller representative ID."""
        a, b = find(a), find(b)
        parent[max(a, b)] = min(a, b)

    uris, texts = {}, {}
    for case in cases:
        if case["group"] == LLM_GROUP:
            continue
        case_id = case["id"]
        uri = case.get("expected_uri")
        if uri is not None:
            union(case_id, uris.setdefault(uri, case_id))
        text = normalize_term(case["input_text"])
        union(case_id, texts.setdefault(text, case_id))
    components = defaultdict(list)
    for case in cases:
        components[find(case["id"])].append(case)
    assignments, buckets = {}, defaultdict(list)
    # Controls retain their grouping links but do not enter development or test.
    for component, members in components.items():
        for case in members:
            if case["group"] in ("EXACT", LLM_GROUP) or case["annotation_status"] not in SCORED:
                assignments[case["id"]] = "control"
        eligible = [c for c in members if c["id"] not in assignments]
        if eligible:
            bucket = (
                "rejection-containing"
                if any(c["expected_action"] == "reject" for c in eligible)
                else "mapping"
            )
            buckets[bucket].append((component, eligible))
    for bucket, components_in_bucket in buckets.items():
        ordered = sorted(
            components_in_bucket,
            key=lambda item: sha256_bytes(f"{seed}:{bucket}:{item[0]}".encode()),
        )
        if len(ordered) < 2:
            raise ValueError("Not enough independent groups for both partitions.")
        # Allocate whole components, not individual cases, while keeping both sides non-empty.
        cut = max(1, min(len(ordered) - 1, round(development_fraction * len(ordered))))
        for i, (_, members) in enumerate(ordered):
            for case in members:
                assignments[case["id"]] = "development" if i < cut else "test"
    counts = {
        part: dict(Counter(c["group"] for c in cases if assignments[c["id"]] == part))
        for part in ("development", "test", "control")
    }
    return {
        "schema_version": "1.0",
        "dataset_sha256": dataset_hash,
        "seed": seed,
        "development_fraction": development_fraction,
        "grouping": (
            "connected components of reference URI and identical normalized input; "
            "semantic families beyond these links are not adjudicated"
        ),
        "status": "retrospective_exploratory",
        "note": (
            "This dataset has already been inspected. "
            "This is not a pristine held-out clinical test. "
            "EXACT, LLM and pending references are controls, excluded from threshold selection."
        ),
        "counts": counts,
        "assignments": assignments,
    }


def validate_split(
    split: JsonObject, cases: list[BenchmarkCase], dataset_hash: str
) -> JsonObject:
    """Verify the dataset hash and reproduce a stored split's assignments.

    Rebuild the manifest using its stored seed and development fraction.
    Raise ``ValueError`` if the dataset fingerprint, assignments, or counts
    differ. Return the original split without modifying it. This check does
    not independently validate clinical concept families or all metadata.
    """
    if split.get("dataset_sha256") != dataset_hash:
        raise ValueError("Split manifest belongs to a different dataset.")
    expected = grouped_split(
        cases,
        dataset_hash,
        seed=split["seed"],
        development_fraction=split["development_fraction"],
    )
    if (
        split.get("assignments") != expected["assignments"]
        or split.get("counts") != expected["counts"]
    ):
        raise ValueError(
            "Split assignments differ from the documented grouped procedure."
        )
    return split


def select_threshold(
    development_cases: list[BenchmarkCase], predictions: list[Prediction]
) -> tuple[JsonObject, list[JsonObject]]:
    """Choose an acceptance threshold using development references only.

    Parameters
    ----------
    development_cases : list of dict
        Non-empty scored references covering exactly SYNONYM, PARAPHRASE,
        TYPO, and NO_MATCH. Callers must supply development cases only.
    predictions : list of dict
        Aligned predictions with finite similarities and candidate URIs.

    Returns
    -------
    best : dict
        Selected threshold, macro decision accuracy, pooled accepted mapping
        precision, and NO_MATCH false acceptance rate on development data.
    curve : list of dict
        The same diagnostics for every candidate threshold in ascending order.

    Raises
    ------
    ValueError
        If inputs are empty or have unequal lengths, required groups are
        missing or extra, scores are non-finite, or references are unscored.

    Notes
    -----
    The objective averages decision accuracy across the four groups, assigning
    each a weight of one quarter regardless of group size. A mapping decision
    is correct only when the reference URI is selected and accepted; a
    rejection decision is correct when the candidate is rejected.

    Ties are resolved by higher pooled accepted precision, then a higher
    threshold. Undefined precision ranks below defined precision. With ``>=``
    acceptance, decisions change immediately above an observed score, so
    candidates include these floating-point successors and the bounds -1/1.
    The function does not establish clinical risk or calibrate probabilities.
    """
    if not development_cases or len(development_cases) != len(predictions):
        raise ValueError(
            "Development cases and predictions must be non-empty and aligned."
        )
    valid_groups = GROUPS[1:]
    if set(c["group"] for c in development_cases) != set(valid_groups):
        raise ValueError(
            "Development data must cover SYNONYM, PARAPHRASE, TYPO, and NO_MATCH only."
        )
    scores = np.array([float(p["similarity"]) for p in predictions])
    if not np.isfinite(scores).all():
        raise ValueError("Development similarities must be finite.")
    if any(c["annotation_status"] not in SCORED for c in development_cases):
        raise ValueError("Threshold selection requires scored references.")
    maps = np.array([c["expected_action"] == "map" for c in development_cases])
    correct = np.array(
        [
            p["mapped_uri"] == c["expected_uri"] if m else False
            for c, p, m in zip(development_cases, predictions, maps, strict=True)
        ]
    )
    masks = {
        g: np.array([c["group"] == g for c in development_cases]) for g in valid_groups
    }
    # >= decisions change immediately above a stored score. Include boundaries.
    candidates = sorted(
        {
            -1.0,
            1.0,
            *(
                float(np.nextafter(s, np.inf))
                for s in scores
                if -1 <= np.nextafter(s, np.inf) <= 1
            ),
        }
    )
    curve = []
    for threshold in candidates:
        accepted = scores >= threshold
        decision_correct = (maps & accepted & correct) | (~maps & ~accepted)
        # Equal group weights prevent the larger TYPO group from dominating selection.
        macro = float(
            np.mean([decision_correct[mask].mean() for mask in masks.values()])
        )
        precision = ratio(int((maps & accepted & correct).sum()), int(accepted.sum()))
        curve.append(
            {
                "threshold": threshold,
                "macro_decision_accuracy": macro,
                "accepted_mapping_precision": precision,
                "no_match_false_acceptance_rate": float(
                    accepted[masks["NO_MATCH"]].mean()
                ),
            }
        )
    # Resolve objective ties by pooled accepted precision, then the higher threshold.
    best = max(
        curve,
        key=lambda r: (
            r["macro_decision_accuracy"],
            (
                r["accepted_mapping_precision"]
                if r["accepted_mapping_precision"] is not None
                else -1
            ),
            r["threshold"],
        ),
    )
    return best, curve


def analyze_threshold(
    result: JsonObject,
    cases: list[BenchmarkCase],
    predictions: list[Prediction],
    split: JsonObject,
) -> JsonObject:
    """Select a threshold on development data and evaluate both partitions.

    Parameters
    ----------
    result : dict
        Source run metadata, including configuration and input identities.
    cases : list of dict
        Full dataset in the order of ``predictions``.
    predictions : list of dict
        Validated saved predictions aligned with the dataset.
    split : dict
        Validated split manifest with development, test, and control labels.

    Returns
    -------
    dict
        Selected threshold, development search curve, development/test
        summaries, and source-run/split provenance.

    Raises
    ------
    ValueError
        If either evaluated partition is empty, lengths differ, or development
        selection or scoring fails validation.

    Notes
    -----
    Controls are omitted. Test references are used only for evaluation at the
    development-selected threshold. No inference or file writing is performed.
    """
    parts = {}
    for part in ("development", "test"):
        rows = [
            (c, p)
            for c, p in zip(cases, predictions, strict=True)
            if split["assignments"][c["id"]] == part
        ]
        if not rows:
            raise ValueError(f"Empty {part} partition.")
        parts[part] = ([r[0] for r in rows], [r[1] for r in rows])
    best, curve = select_threshold(*parts["development"])
    threshold = best["threshold"]
    summaries = {
        part: score_predictions(*values, threshold)["summary"]
        for part, values in parts.items()
    }
    return {
        "schema_version": "1.0",
        "source_run_id": result["run_id"],
        "config_name": result["config_name"],
        "test_file_sha256": result["test_file_sha256"],
        "ontology_file_sha256": result["ontology_file_sha256"],
        "split_sha256": json_hash(split),
        "evaluation_status": split["status"],
        "selection_criterion": CRITERION,
        "selected_threshold": threshold,
        "development_selection": best,
        "development_curve": curve,
        "development_summary": summaries["development"],
        "test_summary": summaries["test"],
        "note": split["note"],
    }
