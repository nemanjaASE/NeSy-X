"""Build provenance records and render or save benchmark reports."""

from __future__ import annotations

from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import TYPE_CHECKING

from ...files import export_id, json_hash, sha256_bytes, write_json
from .inputs import implementation_hashes
from .metrics import score_predictions
from .candidates import retrieval_metrics, validate_prediction
from .models import encoding_options
from ..trace import input_encoder_identity, ontology_identity
from .protocol import GROUPS, LLM_GROUP, NOTES, PROTOCOL
from .types import (
    BenchmarkCase,
    BenchmarkConfig,
    InputIdentities,
    JsonObject,
    MetricStats,
    OntologyEntry,
    Prediction,
)

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer


def build_result(
    config: BenchmarkConfig,
    cases: list[BenchmarkCase],
    ontology: list[OntologyEntry],
    identities: InputIdentities,
    predictions: list[Prediction],
    model: SentenceTransformer | None = None,
    *, onto_vectors=None,
) -> JsonObject:
    """Build a scored result with experiment provenance and a new export ID.

    Parameters
    ----------
    config : dict
        Validated model and encoding configuration.
    cases : list of dict
        Validated benchmark references in dataset order.
    ontology : list of dict
        Candidate catalogue used for prediction.
    identities : dict
        Input paths and file fingerprints returned by ``load_inputs``.
    predictions : list of dict
        Predictions aligned with ``cases``.
    model : SentenceTransformer or None, optional
        Source of device and embedding-dimension metadata, when available.
    onto_vectors : array-like, keyword-only
        Actual catalogue matrix in ontology order, required for its fingerprint.
        It must be the matrix used by predict_cases, not a newly encoded copy.

    Returns
    -------
    dict
        Schema 3.1 result with per-case evaluations, summaries, configuration,
        timestamps, package versions, and input/implementation fingerprints.

    Notes
    -----
    Each call assigns a new export ID but does not rerun inference or write an
    export. Package versions unavailable to importlib.metadata are recorded as
    ``None``. Implementation hashes cover exact source-file bytes, so editing
    documentation also changes those hashes. Scoring and file errors propagate.
    """
    retained = min(config.get("top_k", 5), len(ontology))
    catalogue = {r["uri"]: r["label"] for r in ontology}
    for prediction in predictions:
        validate_prediction(prediction, require_candidates=True, catalogue=catalogue, retained_count=retained)
        if prediction["applied_threshold"] != config["threshold"]:
            raise ValueError("Prediction cutoff disagrees with the run configuration.")
    if onto_vectors is None:
        raise ValueError("Pass onto_vectors to record the actual benchmark embedding index.")
    ontology_info = ontology_identity([r["uri"] for r in ontology], [r["label"] for r in ontology], onto_vectors)
    ontology_info["embedding_provenance"] = {
        "status": "generated_in_run", "model": config["model_name"],
        "requested_revision": config["model_revision"],
        "encoding_arguments": encoding_options(config, "ontology"),
        "pooling": config.get("pooling", "model_default"),
        "max_seq_length": config["max_seq_length"],
    }
    encoder = input_encoder_identity(model, model_name=config["model_name"],
                                     requested_revision=config["model_revision"],
                                     encoding=encoding_options(config, "input")) if model is not None else None
    if encoder is not None:
        encoder["catalogue_compatibility"] = "same_model_instance_with_recorded_role_encoding"
    packages = {}
    for name in (
        "sentence-transformers",
        "transformers",
        "torch",
        "numpy",
        "scikit-learn",
    ):
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            packages[name] = None
    return {
        "schema_version": "3.1",
        "protocol_id": PROTOCOL,
        "run_id": export_id(),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "config_name": config["name"],
        "configuration": dict(config),
        "configuration_sha256": json_hash(config),
        "model": config["model_name"],
        "model_revision": config["model_revision"],
        "threshold": config["threshold"],
        "threshold_operator": ">=",
        "decision_policy": {
            "policy_id": "top1-cosine-threshold-v1", "score": "top1_cosine_similarity",
            "threshold": config["threshold"], "operator": ">=", "scope": "all_expressions_without_polarity",
            "source": {"kind": "manual_reference", "criterion_id": "fixed-config-threshold-v1",
                       "configuration_sha256": json_hash(config)},
        },
        "retrieval": {
            "top_k_requested": config.get("top_k", 5), "top_k_retained": retained,
            "score": "cosine_similarity", "tie_break": "loaded_catalogue_order",
            "margin_definition": "top1_similarity - top2_similarity", "margin_used_for_acceptance": False,
        },
        "ontology": ontology_info,
        "input_encoder": encoder,
        "retrieval_evaluation": retrieval_metrics(cases, predictions, len(ontology)),
        **identities,
        "ontology_count": len(ontology),
        "case_count": len(cases),
        "counting_unit": "one input_text expression per test case",
        "runtime": {
            "packages": packages,
            "device": str(getattr(model, "device", "not-recorded")),
            "embedding_dimension": (
                model.get_sentence_embedding_dimension() if model is not None else None
            ),
        },
        "implementation_sha256": implementation_hashes(),
        "evaluation_notes": NOTES,
        **score_predictions(cases, predictions, config["threshold"]),
    }


def pct(value: float | None) -> str:
    """Return a percentage with two decimals, or an em dash for an undefined rate."""
    return "—" if value is None else f"{value:.2%}"


def llm_outcomes(stats: MetricStats) -> dict[str, int]:
    """Count what happened to the LLM expressions with and without a reference symptom."""
    wrong = stats["accepted_evaluated"] - stats["correct_accepted"] - stats["false_acceptances_on_reject"]
    return {
        "with_symptom": stats["map_cases"],
        "correct": stats["correct_accepted"],
        "wrong": wrong,
        "abstained": stats["map_cases"] - stats["correct_accepted"] - wrong,
        "without_symptom": stats["reject_cases"],
        "correctly_rejected": stats["correct_rejections"],
    }


def metric_table(summary: dict[str, MetricStats]) -> str:
    """Render mapping-group metrics and a separate NO_MATCH table as Markdown.

    ``summary`` must include every group in ``GROUPS``. Undefined rates are
    displayed as an em dash. Pooled TOTAL and annotation summaries are not
    included in this compact table.
    """
    lines = [
        "| Group | Cases | Top-1 accuracy | Accepted precision | "
        "Correct mapping recall | Acceptance rate |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for group in GROUPS[:-1]:
        s = summary[group]
        lines.append(
            f"| {group} | {s['total']} | {pct(s['top1_accuracy'])} | "
            f"{pct(s['accepted_mapping_precision'])} | "
            f"{pct(s['correct_mapping_recall'])} | {pct(s['acceptance_rate'])} |"
        )
    s = summary["NO_MATCH"]
    lines += [
        "",
        "| Group | Cases | Correctly rejected | Incorrectly accepted | False acceptance rate |",
        "|---|---:|---:|---:|---:|",
        f"| NO_MATCH | {s['total']} | {s['correct_rejections']} | "
        f"{s['false_acceptances_on_reject']} | "
        f"{pct(s['no_match_false_acceptance_rate'])} |",
    ]
    if LLM_GROUP in summary:
        s = summary[LLM_GROUP]
        lines += [
            "",
            "Expressions written by the extraction model:",
            "",
            "| Group | With a symptom | Mapped correctly | Mapped wrongly | Abstained | Without a symptom | Correctly rejected |",
            "|---|---:|---:|---:|---:|---:|---:|",
            "| " + " | ".join(map(str, (LLM_GROUP, *llm_outcomes(s).values()))) + " |",
        ]
    return "\n".join(lines)


def result_markdown(result: JsonObject) -> str:
    """Render a result's configuration, group metrics, and interpretation notes.

    Uses the notes stored in ``result``; it does not recalculate metrics or
    modify the result. The returned Markdown has a trailing newline.
    """
    return (
        f"# Semantic mapping results\n\n"
        f"**Configuration:** `{result['config_name']}`  \n"
        f"**Model:** `{result['model']}`  \n"
        f"**Revision:** `{result['model_revision']}`  \n"
        f"**Run:** `{result['run_id']}`  \n"
        f"**Fixed threshold:** {result['threshold']}  \n"
        f"**Dataset SHA-256:** `{result['test_file_sha256']}`  \n"
        f"**Ontology SHA-256:** `{result['ontology_file_sha256']}`\n\n"
        + metric_table(result["summary"])
        + _retrieval_markdown(result)
        + "\n\n## Interpretation\n\n"
        + "\n".join(f"- {note}" for note in result["evaluation_notes"])
        + "\n"
    )


def _retrieval_markdown(result: JsonObject) -> str:
    """Append candidate recall only when the exported run contains it."""
    evaluation = result.get("retrieval_evaluation")
    if not evaluation:
        return ""
    lines = ["", "## Candidate retrieval", "",
             "| Group | k | Effective k | Hits / evaluated | Recall@k | Missing evidence |",
             "|---|---:|---:|---:|---:|---:|"]
    for row in evaluation["rows"]:
        lines.append(f"| {row['group']} | {row['k']} | {row['effective_k']} | {row['correct_in_top_k']} / {row['evaluated_cases']} | {pct(row['recall_at_k'])} | {row['missing_candidate_cases']} |")
    lines.extend(["", evaluation["note"], ""])
    return "\n".join(lines)


def save_result(benchmark_dir: str | Path, result: JsonObject) -> Path:
    """Write a result JSON and Markdown report into its dedicated run directory.

    Parameters
    ----------
    benchmark_dir : str or Path
        Benchmark root containing the ``results`` directory.
    result : dict
        Result returned by ``build_result``, including config name and run ID.

    Returns
    -------
    Path
        Path to ``results/<config_name>/<run_id>/semantic-mapping-results.json``.
        The companion report is ``results.md`` in the same directory.

    Raises
    ------
    FileExistsError
        If the run directory already exists. Existing exports are not replaced.

    Notes
    -----
    The ID comes from the result object; saving does not create a new ID.
    Files are written sequentially, not transactionally. Serialization or
    file-system failures may leave a partially populated output directory.
    """
    run_dir = Path(benchmark_dir) / "results" / result["config_name"] / result["run_id"]
    run_dir.mkdir(parents=True, exist_ok=False)
    path = run_dir / "semantic-mapping-results.json"
    write_json(path, result)
    (run_dir / "results.md").write_text(result_markdown(result), encoding="utf-8")
    return path


def save_threshold_analysis(
    result_path: str | Path, analysis: JsonObject
) -> Path:
    """Export threshold analysis beside its source run without overwriting.

    Parameters
    ----------
    result_path : str or Path
        Existing source run JSON file whose exact bytes will be fingerprinted.
    analysis : dict
        Analysis returned by ``analyze_threshold``.

    Returns
    -------
    Path
        New ``threshold-selection/<export_id>/threshold-selection.json`` path
        beside the source run. A companion ``results.md`` is also written.

    Notes
    -----
    A new export ID is generated on every call. Source-file hash and creation
    time are added to a copy, leaving the supplied dictionary unchanged.
    Writes are sequential; collisions and file-system errors propagate.
    """
    result_path = Path(result_path)
    output_dir = result_path.parent / "threshold-selection" / export_id()
    output_dir.mkdir(parents=True, exist_ok=False)
    analysis = {
        **analysis,
        "source_run_sha256": sha256_bytes(result_path.read_bytes()),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    path = output_dir / "threshold-selection.json"
    write_json(path, analysis)
    text = (
        f"# Threshold selection\n\n"
        f"**Configuration:** `{analysis['config_name']}`  \n"
        f"**Selected threshold:** `{analysis['selected_threshold']:.17g}`\n\n"
        f"{analysis['selection_criterion']}\n\n"
        f"{analysis['note']}\n\n## Development\n\n"
        + metric_table(analysis["development_summary"])
        + "\n\n## Retrospective test partition\n\n"
        + metric_table(analysis["test_summary"])
        + "\n"
    )
    (output_dir / "results.md").write_text(text, encoding="utf-8")
    return path


def comparison_markdown(comparison: JsonObject) -> str:
    """Render a comparison report, retaining support for older result layouts.

    Comparisons with fixed-threshold test rows use ``comparison_report``.
    Older layouts use the legacy Markdown renderer below. Neither branch
    changes the supplied comparison or recomputes its metrics.
    """
    if "fixed_threshold_test_partition" in comparison:
        from .comparison_report import comparison_markdown as render_comparison

        return render_comparison(comparison)
    text = "# Model comparison\n\n" + comparison["note"] + "\n"
    for key, title in (
        (
            "fixed_threshold_full_dataset",
            "Fixed thresholds — full dataset, exploratory",
        ),
        (
            "development_selected_threshold_test_partition",
            "Development-selected thresholds — retrospective test partition",
        ),
    ):
        text += f"\n## {title}\n\n"
        rows = comparison[key]
        if not rows:
            text += "Run notebook 02 for the compared configurations to populate this section.\n"
            continue
        text += (
            "| Configuration | Threshold | Group | Cases | Top-1 | "
            "Accepted precision | Correct mapping recall | Acceptance | "
            "Rejection false acceptance |\n"
            "|---|---:|---|---:|---:|---:|---:|---:|---:|\n"
        )
        for r in rows:
            text += (
                f"| {r['configuration']} | {r['threshold']:.6g} | {r['group']} | "
                f"{r['total']} | {pct(r['top1_accuracy'])} | "
                f"{pct(r['accepted_mapping_precision']) if r['group'] != 'NO_MATCH' else '—'} | "
                f"{pct(r['correct_mapping_recall'])} | {pct(r['acceptance_rate'])} | "
                f"{pct(r['no_match_false_acceptance_rate'])} |\n"
            )
    text += (
        "\nFixed numeric thresholds may represent different operating points across models. "
        "Top-1 is independent of threshold. Compare groups separately. "
        "No clinical validation or pristine held-out generalization claim follows "
        "from this retrospective analysis.\n"
    )
    if comparison["configurations_missing_threshold_analysis"]:
        text += (
            "\nMissing threshold analyses: "
            + ", ".join(comparison["configurations_missing_threshold_analysis"])
            + ".\n"
        )
    return text


def save_comparison(
    benchmark_dir: str | Path, comparison: JsonObject
) -> Path:
    """Save comparison JSON and Markdown in a new export directory.

    Return the path to ``comparisons/<export_id>/comparison.md`` under the
    benchmark root. This basic helper does not export figures, HTML, or CSV;
    the richer export function is provided by ``comparison_report``.
    Directory collisions and sequential-write errors propagate to the caller.
    """
    output_dir = Path(benchmark_dir) / "comparisons" / export_id()
    output_dir.mkdir(parents=True, exist_ok=False)
    write_json(output_dir / "comparison.json", comparison)
    path = output_dir / "comparison.md"
    path.write_text(comparison_markdown(comparison), encoding="utf-8")
    return path
