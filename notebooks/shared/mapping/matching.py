"""Shared utilities for ontology-based semantic mapping."""

import math
from collections.abc import Mapping
from numbers import Real

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def normalize_term(value):
    """Normalize text for comparison without changing the original input."""
    return " ".join(value.casefold().split())


OBSOLETE_LABEL_RULE = "label.strip().casefold().startswith('obsolete ')"


def is_obsolete_label(label):
    """Return whether a catalogue label carries the SYMP obsolete prefix.

    Implements ``OBSOLETE_LABEL_RULE``, the rule recorded in the benchmark
    dataset manifest, so the pipeline and benchmark exclude the same concepts.
    """
    return label.strip().casefold().startswith("obsolete ")


def prepare_findings(symptoms):
    """Deduplicate findings within each polarity group."""
    findings = []
    seen = set()

    for kind in ("present", "absent"):
        terms = symptoms.get(kind)

        if not isinstance(terms, list):
            raise TypeError(f"'{kind}' must be a list of symptom strings.")

        for term in terms:
            if not isinstance(term, str) or not normalize_term(term):
                raise ValueError("Symptom must be a non-empty string.")

            key = (kind, normalize_term(term))

            if key not in seen:
                findings.append(
                    {
                        "input_symptom": term,
                        "kind": kind,
                    }
                )
                seen.add(key)

    return findings


def validate_vectors(values, expected_rows, name):
    """Return a finite, non-zero, two-dimensional embedding matrix."""
    try:
        vectors = np.asarray(values, dtype=float)
    except (TypeError, ValueError) as error:
        raise ValueError(
            f"{name} embeddings must be numeric vectors of equal length."
        ) from error

    if vectors.ndim != 2 or vectors.shape[0] != expected_rows or vectors.shape[1] == 0:
        raise ValueError(f"{name} embeddings have an invalid shape.")

    if not np.isfinite(vectors).all() or np.any(np.linalg.norm(vectors, axis=1) == 0):
        raise ValueError(f"{name} embeddings must be finite, non-zero vectors.")

    return vectors


def encode_texts(texts, *, model, prefix=None, normalize_embeddings=None, batch_size=None):
    """Encode original expressions with an explicit, optional text policy."""
    if model is None:
        raise RuntimeError("Embedding model is not initialized.")
    if not isinstance(texts, list) or any(not isinstance(text, str) or not text.strip() for text in texts):
        raise ValueError("Texts must be a list of non-empty strings.")
    options = {}
    if prefix is not None:
        if not isinstance(prefix, str):
            raise TypeError("Encoding prefix must be a string.")
        texts = [prefix + text for text in texts]
        # Explicit prefixes disable any hidden default prompt from the model.
        options["prompt"] = ""
    if normalize_embeddings is not None:
        if not isinstance(normalize_embeddings, bool):
            raise TypeError("normalize_embeddings must be a boolean.")
        options["normalize_embeddings"] = normalize_embeddings
    if batch_size is not None:
        if type(batch_size) is not int or batch_size < 1:
            raise ValueError("Encoding batch size must be a positive integer.")
        options["batch_size"] = batch_size
    return model.encode(texts, **options)


def resolve_thresholds(threshold):
    """Validate a scalar or a complete polarity-to-threshold mapping.

    Return a new ``{"present": float, "absent": float}`` dictionary. A scalar
    supplies the same cutoff for both polarities. A mapping must contain exactly
    these two keys, with finite real, non-boolean values in [-1, 1]. Reject
    incomplete mappings rather than silently substituting another cutoff.
    Input mappings are not modified. Invalid configurations raise ValueError.
    """
    if isinstance(threshold, Mapping):
        if set(threshold) != {"present", "absent"}:
            raise ValueError("Threshold mapping must contain exactly 'present' and 'absent'.")
        values = threshold
    else:
        values = {"present": threshold, "absent": threshold}
    resolved = {}
    for kind in ("present", "absent"):
        value = values[kind]
        if isinstance(value, bool) or not isinstance(value, Real):
            raise ValueError(f"Threshold for '{kind}' must be a finite number in [-1, 1].")
        if not math.isfinite(value) or not -1 <= value <= 1:
            raise ValueError(f"Threshold for '{kind}' must be a finite number in [-1, 1].")
        resolved[kind] = float(value)
    return resolved


def map_findings(
    findings,
    *,
    model,
    onto_uris,
    onto_labels,
    onto_vectors,
    threshold,
    encoding=None,
    top_k=5,
):
    """Return the top-1 decision and up to ``top_k`` ranked candidates.

    Ranking uses cosine similarity over the complete catalogue. Equal scores
    retain catalogue order, matching the previous ``argmax`` tie rule. The
    threshold is applied to the top-1 score only: additional candidates and
    ``mapping_margin`` are descriptive and never change the decision.

    ``threshold`` accepts a scalar or a complete ``present``/``absent`` mapping.
    A scalar does not require finding polarity, preserving benchmark calls.
    A threshold mapping requires every finding to have a valid ``kind``.
    Each record's ``applied_threshold``, ``is_match``, ``decision`` and
    ``decision_reason`` are derived together from the same cutoff using >=.
    Invalid thresholds or missing/unknown polarity raise ValueError before
    encoding. Threshold configuration is validated even for an empty case.

    Each candidate contains a one-based rank, URI, label, and unrounded score.
    ``mapping_margin`` is the first score minus the second retained score, or
    None when fewer than two candidates are retained. Rejected findings keep
    all these details. Similarities and margins are not calibrated probabilities.

    ``top_k`` must be a positive integer and is capped at catalogue size.
    Catalogue URIs must be unique. Existing model/vector validation still
    applies; an empty findings list returns an empty result without encoding.
    """
    if type(top_k) is not int or top_k < 1:
        raise ValueError("top_k must be a positive integer.")

    thresholds = resolve_thresholds(threshold)
    if isinstance(threshold, Mapping):
        finding_thresholds = []
        for finding in findings:
            kind = finding.get("kind")
            if not isinstance(kind, str) or kind not in thresholds:
                raise ValueError("Each finding must have kind 'present' or 'absent' when using polarity thresholds.")
            finding_thresholds.append(thresholds[kind])
    else:
        finding_thresholds = [thresholds["present"]] * len(findings)

    if not findings:
        return []

    if model is None:
        raise RuntimeError("Embedding model is not initialized.")

    if len(onto_uris) == 0 or len(onto_uris) != len(onto_labels):
        raise ValueError("Ontology URIs and labels must have the same non-zero length.")
    if len(set(onto_uris)) != len(onto_uris):
        raise ValueError("Ontology candidate URIs must be unique.")

    ontology_vectors = validate_vectors(
        onto_vectors,
        len(onto_uris),
        "Ontology",
    )

    query_vectors = validate_vectors(
        encode_texts([finding["input_symptom"] for finding in findings], model=model, **(encoding or {})),
        len(findings),
        "Input",
    )

    if query_vectors.shape[1] != ontology_vectors.shape[1]:
        raise ValueError("Input and ontology embedding dimensions do not match.")

    similarities = cosine_similarity(
        query_vectors,
        ontology_vectors,
    )

    if not np.isfinite(similarities).all():
        raise ValueError("Cosine similarity returned non-finite values.")

    matches = []

    for finding, similarities_row, applied_threshold in zip(
        findings, similarities, finding_thresholds, strict=True
    ):
        # Stable sorting preserves the original top-1 choice in exact ties.
        ranked_indices = np.argsort(-similarities_row, kind="stable")[:top_k]
        best_idx = int(ranked_indices[0])
        similarity = float(similarities_row[best_idx])
        candidates = [
            {
                "rank": rank,
                "uri": onto_uris[int(index)],
                "label": onto_labels[int(index)],
                "similarity": float(similarities_row[index]),
            }
            for rank, index in enumerate(ranked_indices, start=1)
        ]
        margin = (
            candidates[0]["similarity"] - candidates[1]["similarity"]
            if len(candidates) > 1 else None
        )
        is_match = similarity >= applied_threshold

        matches.append(
            {
                **finding,
                "mapped_symptom": onto_labels[best_idx],
                "mapped_uri": onto_uris[best_idx],
                "similarity": similarity,
                "applied_threshold": applied_threshold,
                "is_match": is_match,
                "decision": "accepted" if is_match else "abstained",
                "decision_reason": (
                    "top1_at_or_above_threshold" if is_match else "top1_below_threshold"
                ),
                "candidates": candidates,
                "mapping_margin": margin,
            }
        )

    return matches
