"""Read, validate, and fingerprint benchmark configurations and input data."""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any, cast

from ...files import fingerprint_sources, read_json, sha256_bytes
from .protocol import GROUPS, IMPLEMENTATION_FILES, LLM_GROUP, SCORED
from .types import BenchmarkCase, BenchmarkConfig, InputIdentities, OntologyEntry
from ..matching import normalize_term


def load_config(path: str | Path) -> BenchmarkConfig:
    """Load a configuration and validate its supported fields.

    Parameters
    ----------
    path : str or Path
        Path to a model configuration JSON file.

    Returns
    -------
    dict
        The configuration, with its original values preserved.

    Raises
    ------
    ValueError
        If required fields, value types, naming rules, revision format,
        batch sizes, sequence length, or threshold constraints are invalid.

    Notes
    -----
    A full 40-character lowercase commit hash is required. Validation checks
    its format; repository availability is checked when the model is loaded.
    The optional ``pooling`` field accepts ``"model_default"`` or ``"cls"``.
    Optional ``top_k`` defaults to five without modifying the config object.
    Omitting optional fields preserves the original configuration hash.
    File-system and JSON decoding errors propagate to the caller.
    """
    config = read_json(path)
    required = {
        "name",
        "model_name",
        "model_revision",
        "input_prefix",
        "ontology_prefix",
        "normalize_embeddings",
        "threshold",
        "batch_size",
        "mapping_batch_size",
        "max_seq_length",
    }
    optional = {"pooling", "top_k"}
    if (
        not isinstance(config, dict)
        or not required <= config.keys()
        or not config.keys() <= required | optional
    ):
        raise ValueError("Configuration must contain all required fields and only documented optional fields.")
    if config.get("pooling", "model_default") not in ("model_default", "cls"):
        raise ValueError("pooling must be either 'model_default' or 'cls'.")
    if not isinstance(config["name"], str) or not re.fullmatch(
        r"[a-z0-9][a-z0-9_-]*", config["name"]
    ):
        raise ValueError("Configuration name must be a safe lowercase directory name.")
    if not isinstance(config["model_name"], str) or not config["model_name"].strip():
        raise ValueError("A model name is required.")
    if not isinstance(config["model_revision"], str) or not re.fullmatch(
        r"[0-9a-f]{40}", config["model_revision"]
    ):
        raise ValueError("Pin model_revision to a full 40-character repository commit.")
    if not all(isinstance(config[k], str) for k in ("input_prefix", "ontology_prefix")):
        raise ValueError(
            "Encoding prefixes must be strings, including an explicit empty string."
        )
    if not isinstance(config["normalize_embeddings"], bool):
        raise ValueError("normalize_embeddings must be a boolean.")
    for key in ("batch_size", "mapping_batch_size", "max_seq_length"):
        if type(config[key]) is not int or config[key] < 1:
            raise ValueError(f"{key} must be a positive integer.")
    if type(config.get("top_k", 5)) is not int or config.get("top_k", 5) < 1:
        raise ValueError("top_k must be a positive integer.")
    validate_threshold(config["threshold"])
    return cast(BenchmarkConfig, config)


def validate_threshold(value: int | float) -> None:
    """Require a finite numeric threshold in the inclusive interval [-1, 1].

    Raise ``ValueError`` for an invalid value, including booleans. Return
    ``None`` on success; no probability interpretation is implied.
    """
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or not -1 <= value <= 1
    ):
        raise ValueError("Threshold must be a finite number between -1 and 1.")


def load_inputs(
    benchmark_dir: str | Path,
) -> tuple[list[BenchmarkCase], list[OntologyEntry], InputIdentities]:
    """Load and validate the shared dataset and ontology catalogue.

    Parameters
    ----------
    benchmark_dir : str or Path
        Benchmark root containing ``datasets/symptom-full-test.json`` and
        ``datasets/ontology-symptoms.json``.

    Returns
    -------
    cases : list of dict
        Validated benchmark cases in their original file order.
    ontology : list of dict
        Unique URI/label pairs sorted by URI for stable candidate ordering.
    identities : dict
        Resolved input paths and SHA-256 digests of the exact file bytes.

    Raises
    ------
    ValueError
        If catalogue structure, URI/label uniqueness, or case validation fails.

    Notes
    -----
    Validation establishes structural consistency, not annotation quality.
    No candidates are filtered and no embeddings are loaded by this function.
    File-system and JSON decoding errors propagate to the caller.
    """
    dataset_dir = Path(benchmark_dir) / "datasets"
    test_path = dataset_dir / "symptom-full-test.json"
    ontology_path = dataset_dir / "ontology-symptoms.json"
    cases, ontology = read_json(test_path), read_json(ontology_path)
    if not isinstance(ontology, list) or not ontology:
        raise ValueError("The ontology catalogue must be a non-empty list.")
    for row in ontology:
        if not isinstance(row, dict) or set(row) != {"uri", "label"}:
            raise ValueError("Each ontology row must contain uri and label only.")
        if any(
            not isinstance(row[k], str) or not row[k].strip() for k in ("uri", "label")
        ):
            raise ValueError("Ontology URIs and labels must be non-empty strings.")
    if len({r["uri"] for r in ontology}) != len(ontology):
        raise ValueError("Duplicate ontology URIs.")
    if len({r["label"] for r in ontology}) != len(ontology):
        raise ValueError("Duplicate ontology labels.")
    ontology = sorted(ontology, key=lambda r: r["uri"])
    validate_cases(cases, {r["uri"] for r in ontology})
    identities = {
        "test_file": str(test_path.resolve()),
        "test_file_sha256": sha256_bytes(test_path.read_bytes()),
        "ontology_file": str(ontology_path.resolve()),
        "ontology_file_sha256": sha256_bytes(ontology_path.read_bytes()),
    }
    return (
        cast(list[BenchmarkCase], cases),
        cast(list[OntologyEntry], ontology),
        cast(InputIdentities, identities),
    )


def validate_cases(
    cases: Any, ontology_uris: set[str]
) -> None:
    """Check case identifiers, groups, annotation states, and reference URIs.

    Parameters
    ----------
    cases : list of dict
        Non-empty dataset with unique IDs and non-empty input expressions.
    ontology_uris : set of str
        Allowed target URIs from the candidate catalogue.

    Raises
    ------
    ValueError
        If a case violates the supported schema or reference constraints.

    Notes
    -----
    Scored references must request either mapping to a catalogue URI or
    rejection with a null URI. Pending references require both a null action
    and a null URI. Expected-label agreement and clinical correctness are not
    checked. Successful validation returns ``None`` and leaves cases unchanged.
    """
    if not isinstance(cases, list) or not cases:
        raise ValueError("The dataset must be a non-empty list.")
    seen = set()
    for case in cases:
        if not isinstance(case, dict):
            raise ValueError("Every case must be an object.")
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id.strip() or case_id in seen:
            raise ValueError("Case IDs must be unique non-empty strings.")
        seen.add(case_id)
        if case.get("group") not in (*GROUPS, LLM_GROUP):
            raise ValueError(f"Unsupported group in {case_id}.")
        if not isinstance(case.get("input_text"), str) or not normalize_term(
            case["input_text"]
        ):
            raise ValueError(f"Empty input expression in {case_id}.")
        status = case.get("annotation_status")
        action, uri = case.get("expected_action"), case.get("expected_uri")
        if status == "pending_review":
            if action is not None or uri is not None:
                raise ValueError("Pending references must have null action and URI.")
        elif status not in SCORED:
            raise ValueError(f"Unsupported annotation status in {case_id}.")
        elif action == "map":
            if uri not in ontology_uris:
                raise ValueError(
                    f"Reference URI is absent from the catalogue: {case_id}."
                )
        elif action == "reject":
            if uri is not None:
                raise ValueError("Rejection references must have a null URI.")
        else:
            raise ValueError(f"Expected map or reject in {case_id}.")


def implementation_hashes() -> dict[str, str]:
    """Fingerprint the complete shared implementation used by the benchmark.

    Include package modules, protocol/type definitions and the semantic-mapping
    helper. Hash exact file bytes so documentation edits remain visible in
    experiment provenance.
    """
    return fingerprint_sources(IMPLEMENTATION_FILES)
