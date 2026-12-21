"""Public API of the semantic-mapping benchmark: evaluation, threshold selection and reporting.

Notebooks import it as ``from shared.mapping import benchmark as bench``.
Implementations are grouped by responsibility within this package; see
README.md for the module map and experimental protocol. Restart notebook
kernels after changing package modules to refresh cached imports together.
"""

from ...files import export_id, json_hash, read_json, sha256_bytes, write_json
from ..matching import encode_texts, map_findings, normalize_term, validate_vectors
from .protocol import CRITERION, GROUPS, NOTES, PROTOCOL, SCORED
from .types import (
    BenchmarkCase,
    BenchmarkConfig,
    EvaluationRecord,
    InputIdentities,
    JsonObject,
    MetricStats,
    OntologyEntry,
    Prediction,
    ScoringResult,
)
from .inputs import (
    implementation_hashes,
    load_config,
    load_inputs,
    validate_cases,
    validate_threshold,
)
from .models import (
    encoding_options,
    create_model,
    encode_catalogue,
    predict_cases,
)
from .metrics import (
    ratio,
    new_stats,
    finish_stats,
    score_predictions,
)
from .thresholds import (
    grouped_split,
    validate_split,
    select_threshold,
    analyze_threshold,
)
from .runs import (
    predictions_from_result,
    discover_runs,
    load_saved_run,
    compare_runs,
)
from .exports import (
    build_result,
    pct,
    metric_table,
    result_markdown,
    save_result,
    save_threshold_analysis,
    comparison_markdown,
    save_comparison,
)

__all__ = [
    "BenchmarkCase",
    "BenchmarkConfig",
    "CRITERION",
    "EvaluationRecord",
    "GROUPS",
    "InputIdentities",
    "JsonObject",
    "MetricStats",
    "NOTES",
    "OntologyEntry",
    "PROTOCOL",
    "Prediction",
    "SCORED",
    "ScoringResult",
    "analyze_threshold",
    "build_result",
    "compare_runs",
    "comparison_markdown",
    "create_model",
    "discover_runs",
    "encode_catalogue",
    "encode_texts",
    "encoding_options",
    "export_id",
    "finish_stats",
    "grouped_split",
    "implementation_hashes",
    "json_hash",
    "load_config",
    "load_inputs",
    "load_saved_run",
    "map_findings",
    "metric_table",
    "new_stats",
    "normalize_term",
    "pct",
    "predict_cases",
    "predictions_from_result",
    "ratio",
    "read_json",
    "result_markdown",
    "save_comparison",
    "save_result",
    "save_threshold_analysis",
    "score_predictions",
    "select_threshold",
    "sha256_bytes",
    "validate_cases",
    "validate_split",
    "validate_threshold",
    "validate_vectors",
    "write_json",
]
