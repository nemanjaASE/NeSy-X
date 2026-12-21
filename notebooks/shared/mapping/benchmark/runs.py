"""Validate saved predictions and assemble comparisons across model runs."""

from __future__ import annotations

import math
from collections.abc import Collection
from pathlib import Path
from typing import cast

from ...files import json_hash, read_json
from .candidates import validate_prediction
from .protocol import PROTOCOL
from .types import BenchmarkCase, InputIdentities, JsonObject, Prediction


def predictions_from_result(
    result: JsonObject, cases: list[BenchmarkCase], identities: InputIdentities
) -> list[Prediction]:
    """Validate a saved run and recover predictions in current dataset order.

    Parameters
    ----------
    result : dict
        Saved schema 3.0 or 3.1 result for the supported protocol.
    cases : list of dict
        Current validated benchmark references.
    identities : dict
        Current dataset and ontology fingerprints from ``load_inputs``.

    Returns
    -------
    list of dict
        Existing saved prediction records, ordered to match ``cases``.
        Records are returned by reference rather than copied.

    Raises
    ------
    ValueError
        If schema, protocol, input identities, configuration consistency,
        case coverage, reference annotations, or saved scores are invalid.

    Notes
    -----
    Checks support reuse of stored scores without rerunning the model.
    Recorded implementation hashes are not required to match current code.
    """
    if result.get("schema_version") not in {"3.0", "3.1"} or result.get("protocol_id") != PROTOCOL:
        raise ValueError("Use a schema 3.0 or 3.1 run with a recorded ontology snapshot.")
    for key in ("test_file_sha256", "ontology_file_sha256"):
        if result.get(key) != identities[key]:
            raise ValueError(f"Result does not match the current {key}.")
    if result.get("case_count") != len(cases) or set(result.get("matches", {})) != {
        c["id"] for c in cases
    }:
        raise ValueError("Result case IDs do not match the current dataset.")
    if json_hash(result.get("configuration")) != result.get("configuration_sha256"):
        raise ValueError("The saved configuration fingerprint does not match.")
    config = result["configuration"]
    for result_key, config_key in (
        ("config_name", "name"),
        ("model", "model_name"),
        ("model_revision", "model_revision"),
        ("threshold", "threshold"),
    ):
        if result.get(result_key) != config.get(config_key):
            raise ValueError("Result settings disagree with the saved configuration.")
    rich = result["schema_version"] == "3.1"
    catalogue = None
    retained = None
    if rich:
        ontology = read_json(identities["ontology_file"])
        catalogue = {r["uri"]: r["label"] for r in sorted(ontology, key=lambda r: r["uri"])}
        retained = min(config.get("top_k", 5), len(catalogue))
        if (result.get("ontology_count") != len(catalogue)
            or result.get("retrieval", {}).get("top_k_retained") != retained
            or result.get("retrieval", {}).get("top_k_requested") != config.get("top_k", 5)):
            raise ValueError("Retrieval metadata disagrees with the configuration or catalogue.")
        policy = result.get("decision_policy", {})
        if policy.get("threshold") != result["threshold"] or policy.get("operator") != ">=":
            raise ValueError("Saved decision policy is inconsistent.")
    predictions = []
    for case in cases:
        values = result["matches"][case["id"]]
        if not isinstance(values, list) or len(values) != 1:
            raise ValueError("Expected one saved prediction per case ID.")
        record = values[0]
        for key in (
            "group",
            "annotation_status",
            "expected_action",
            "expected_uri",
            "expected_label",
        ):
            if record.get(key) != case.get(key):
                raise ValueError(
                    f"Saved reference differs from the dataset: {case['id']}."
                )
        if record.get("input_symptom") != case["input_text"] or not math.isfinite(
            record["similarity"]
        ):
            raise ValueError("Saved input or similarity is invalid.")
        validate_prediction(record, require_candidates=rich, catalogue=catalogue, retained_count=retained)
        if rich and record["applied_threshold"] != result["threshold"]:
            raise ValueError("Saved applied threshold disagrees with the source run.")
        predictions.append(record)
    return cast(list[Prediction], predictions)


def discover_runs(
    benchmark_dir: str | Path, config_names: Collection[str] | None = None
) -> tuple[list[tuple[Path, JsonObject]], list[str]]:
    """Find the most recent supported export for each requested configuration.

    Parameters
    ----------
    benchmark_dir : str or Path
        Benchmark root whose ``results`` tree is searched recursively.
    config_names : collection of str or None, optional
        Configuration names to include. ``None`` or an empty collection
        includes all names.

    Returns
    -------
    runs : list of (Path, dict)
        One run per configuration, sorted by configuration name. Selection
        uses the recorded ``created_at`` value, never evaluation performance.
    skipped : list of str
        Paths excluded because their schema or protocol is unsupported.

    Notes
    -----
    Detailed compatibility checks are performed later by
    ``predictions_from_result``. Malformed JSON and missing required metadata
    are not silently skipped; their errors propagate to the caller.
    """
    found, skipped = {}, []
    for path in sorted(
        (Path(benchmark_dir) / "results").glob("**/semantic-mapping-results.json")
    ):
        result = read_json(path)
        if (
            result.get("schema_version") not in {"3.0", "3.1"}
            or result.get("protocol_id") != PROTOCOL
        ):
            skipped.append(str(path))
            continue
        name = result["config_name"]
        if config_names and name not in config_names:
            continue
        if name not in found or result["created_at"] > found[name][1]["created_at"]:
            found[name] = (path, result)
    return [found[k] for k in sorted(found)], skipped


def load_saved_run(
    benchmark_dir: str | Path, config_name: str, *, run_id: str | None = None,
) -> tuple[Path, JsonObject]:
    """Load the latest supported export or pin a run by its directory ID.

    Resolve paths under ``results/<config_name>/<run_id>/`` so notebooks remain
    portable across machines. ``None`` selects by recorded creation time using
    :func:`discover_runs`; it does not select by performance or silently fall
    back after a data mismatch. Call :func:`predictions_from_result` afterwards
    to validate the dataset, catalogue and individual prediction records.

    Raise ``FileNotFoundError`` for a missing run and ``ValueError`` for an
    invalid identifier, unsupported format or conflicting saved identity.
    """
    for name, value in (("config_name", config_name), ("run_id", run_id)):
        if value is None and name == "run_id":
            continue
        if (not isinstance(value, str) or not value or value.strip() != value
                or value in {".", ".."} or any(c in value for c in '/\\:*?"<>|')):
            raise ValueError(f"{name} must be a single non-empty directory name.")
    if run_id is None:
        runs, _ = discover_runs(benchmark_dir, [config_name])
        if not runs:
            raise FileNotFoundError(
                f"No supported saved run found for {config_name}. Run notebook 01 first."
            )
        path, result = runs[0]
    else:
        path = Path(benchmark_dir) / "results" / config_name / run_id / "semantic-mapping-results.json"
        result = read_json(path)
        if result.get("run_id") != run_id:
            raise ValueError("Saved run ID does not match the requested directory ID.")
    if result.get("schema_version") not in {"3.0", "3.1"} or result.get("protocol_id") != PROTOCOL:
        raise ValueError("Saved run uses an unsupported schema or mapping protocol.")
    if result.get("config_name") != config_name:
        raise ValueError("Saved run belongs to a different configuration.")
    return path, result


def compare_runs(
    runs: list[tuple[Path, JsonObject]],
    cases: list[BenchmarkCase],
    identities: InputIdentities,
    split: JsonObject,
    *,
    policy_name: str = "cost_sensitive_primary",
    analysis_ids: dict[str, str | None] | None = None,
) -> JsonObject:
    """Compare saved runs using one common policy exported by notebook 02.

    Read ``threshold-policies`` exports, validate their provenance and common
    assumptions, then rescore the same test cases at their recorded thresholds.
    ``analysis_ids`` pins exports by configuration; omission selects the latest
    export directory. Missing and infeasible policies remain explicit. No legacy
    single-threshold fallback, model inference or threshold optimization occurs.

    See :func:`shared.mapping.benchmark.comparison.build_comparison` for the data contract.
    """
    from .comparison import build_comparison

    return build_comparison(runs, cases, identities, split,
                            policy_name=policy_name, analysis_ids=analysis_ids)
