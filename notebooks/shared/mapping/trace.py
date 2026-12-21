"""Describe mapping policy, catalogue identity, and observed encoder provenance.

These helpers do not load models, query Neo4j, select thresholds, or write files.
Unknown provenance remains explicit; fingerprints identify data but do not
establish semantic correctness or input/catalogue embedding compatibility.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from importlib.metadata import PackageNotFoundError, version
from typing import Any

import numpy as np

from .matching import resolve_thresholds, validate_vectors


def _canonical_bytes(value: Any) -> bytes:
    """Encode JSON as UTF-8 with sorted keys and no insignificant whitespace."""
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def manual_threshold_policy(threshold: float | Mapping[str, float]) -> dict[str, Any]:
    """Describe manually specified shared or polarity-specific cutoffs.

    A scalar supplies one cutoff for both polarities. A mapping must specify
    both present and absent, using the same validation as map_findings.
    Polarity mode reflects whether the resolved values are equal, not the input
    representation. No benchmark selection or empirical justification is implied.
    """
    thresholds = resolve_thresholds(threshold)
    return {
        "policy_id": "top1-cosine-threshold-v1",
        "score": "top1_cosine_similarity",
        "operator": ">=",
        "polarity_mode": (
            "shared_threshold" if thresholds["present"] == thresholds["absent"]
            else "polarity_specific_thresholds"
        ),
        "thresholds": thresholds,
        "source": {
            "kind": "manual_reference",
            "criterion_id": "manual-reference-v1",
            "benchmark_run_id": None,
            "selection_artifact_path": None,
            "selection_artifact_sha256": None,
        },
    }


def ontology_identity(
    uris: list[str], labels: list[str], vectors: Any,
) -> dict[str, Any]:
    """Identify both the concept catalogue and the exact loaded vector index.

    Catalogue SHA-256 covers compact, sorted-key UTF-8 JSON containing URI/label
    records sorted by URI. Index SHA-256 covers an ordered JSON header, one LF
    byte, then the aligned embedding matrix as C-order little-endian float64.
    The header includes URI/label records in loaded order, shape, and dtype.

    Reordering aligned concepts leaves the catalogue hash unchanged but changes
    the index hash. Any stored-vector change changes the index identity, even
    if cosine scores would remain equivalent. Hashes are not ontology releases,
    graph snapshots, or evidence of how the stored embeddings were generated.

    Raise ValueError for missing/duplicate identifiers, invalid labels, or
    invalid vectors. Labels need not be unique for hashing.
    """
    if not uris or len(uris) != len(labels):
        raise ValueError("Catalogue URIs and labels must have the same non-zero length.")
    if any(not isinstance(value, str) or not value.strip() for value in (*uris, *labels)):
        raise ValueError("Catalogue URIs and labels must be non-empty strings.")
    if len(set(uris)) != len(uris):
        raise ValueError("Catalogue URIs must be unique.")
    matrix = np.ascontiguousarray(validate_vectors(vectors, len(uris), "Ontology"), dtype="<f8")
    records = [{"uri": uri, "label": label} for uri, label in zip(uris, labels, strict=True)]
    catalogue_bytes = _canonical_bytes({
        "format": "uri-label-catalogue-v1",
        "concepts": sorted(records, key=lambda item: item["uri"]),
    })
    header = {
        "format": "ordered-cosine-index-v1", "concepts": records,
        "shape": list(matrix.shape), "dtype": "<f8", "order": "C",
    }
    index_hash = hashlib.sha256(_canonical_bytes(header) + b"\n")
    index_hash.update(memoryview(matrix).cast("B"))
    return {
        "identity_version": "ontology-index-v1",
        "concept_count": len(records),
        "embedding_dimension": int(matrix.shape[1]),
        "catalogue_sha256": hashlib.sha256(catalogue_bytes).hexdigest(),
        "index_sha256": index_hash.hexdigest(),
        "catalogue_hash_format": "uri-label-catalogue-v1",
        "index_hash_format": "ordered-cosine-index-v1",
        "embedding_provenance": {
            "status": "unverified",
            "note": "Stored-vector model revision and encoding policy were not supplied.",
        },
    }


def input_encoder_identity(
    model: Any, *, model_name: str, requested_revision: str | None,
    encoding: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Record the loaded input encoder without assuming catalogue compatibility.

    Record supplied encode_texts arguments, model modules, maximum sequence
    length, and the active text prompt. Omitted encoding options retain library
    defaults; package versions are recorded to identify those defaults.

    A Hugging Face commit is reported only when exposed by the loaded backbone
    configuration. This identifies the backbone, not necessarily every module
    in a SentenceTransformer repository. An unpinned requested revision remains
    explicitly unpinned. None as model means that initialization was skipped.
    """
    arguments = json.loads(_canonical_bytes(encoding or {}))
    packages = {}
    for package in ("sentence-transformers", "transformers", "torch", "numpy", "scikit-learn"):
        try:
            packages[package] = version(package)
        except PackageNotFoundError:
            packages[package] = None
    base = {
        "model_name": model_name,
        "requested_revision": requested_revision,
        "revision_pinned": bool(requested_revision and re.fullmatch(r"[0-9a-fA-F]{40}", requested_revision)),
        "encoding_arguments": arguments,
        "runtime_packages": packages,
        "catalogue_compatibility": "not_verified",
    }
    if model is None:
        return {
            **base, "status": "not_loaded_empty_input", "backbone_commit": None,
            "max_seq_length": None, "modules": [], "effective_prompt": None,
        }
    modules = []
    commits = set()
    for module in model.children():
        description = {"type": f"{type(module).__module__}.{type(module).__name__}"}
        if type(module).__name__ == "Pooling":
            description["configuration"] = json.loads(_canonical_bytes(module.get_config_dict()))
        modules.append(description)
        backbone_config = getattr(getattr(module, "auto_model", None), "config", None)
        commit = getattr(backbone_config, "_commit_hash", None)
        if isinstance(commit, str) and re.fullmatch(r"[0-9a-fA-F]{40}", commit):
            commits.add(commit)
    default_prompt_name = getattr(model, "default_prompt_name", None)
    prompts = getattr(model, "prompts", {})
    explicit_prefix = arguments.get("prefix")
    prompt = (
        explicit_prefix if explicit_prefix is not None
        else prompts.get(default_prompt_name, "") if default_prompt_name else ""
    )
    return {
        **base, "status": "loaded",
        "backbone_commit": next(iter(commits)) if len(commits) == 1 else None,
        "max_seq_length": int(model.max_seq_length),
        "modules": modules,
        "default_prompt_name": default_prompt_name,
        "effective_prompt": prompt,
        "prompt_source": "explicit_prefix" if explicit_prefix is not None else "model_default",
    }
