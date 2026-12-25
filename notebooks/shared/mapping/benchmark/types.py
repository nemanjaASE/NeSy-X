"""Typed dictionary contracts for benchmark data; validation remains explicit.

These records retain their JSON-compatible dictionary representation. Type hints
help editors and static analysis; they do not validate data at runtime.
"""

from typing import Any, Literal, NotRequired, TypeAlias, TypedDict

JsonObject: TypeAlias = dict[str, Any]
Group: TypeAlias = Literal["EXACT", "SYNONYM", "PARAPHRASE", "TYPO", "NO_MATCH", "LLM"]
AnnotationStatus: TypeAlias = Literal[
    "ontology_label_control",
    "synthetic_target_control",
    "ontology_synonym_reference",
    "assistant_annotated",
    "reviewed",
    "pending_review",
]


class BenchmarkConfig(TypedDict):
    """Validated model identity, preprocessing policy, and execution settings."""

    name: str
    model_name: str
    model_revision: str
    input_prefix: str
    ontology_prefix: str
    normalize_embeddings: bool
    threshold: float
    batch_size: int
    mapping_batch_size: int
    max_seq_length: int
    pooling: NotRequired[Literal["model_default", "cls"]]
    top_k: NotRequired[int]


class BenchmarkCase(TypedDict):
    """One input expression and its reference action, concept, and provenance."""

    id: str
    group: Group
    input_text: str
    expected_action: Literal["map", "reject"] | None
    expected_uri: str | None
    annotation_status: AnnotationStatus
    expected_label: NotRequired[str | None]


class OntologyEntry(TypedDict):
    """One candidate concept; list position determines embedding-row position."""

    uri: str
    label: str


class InputIdentities(TypedDict):
    """Resolved input paths and fingerprints of their exact file bytes."""

    test_file: str
    test_file_sha256: str
    ontology_file: str
    ontology_file_sha256: str


class Candidate(TypedDict):
    """A distinct retained concept in deterministic similarity order."""

    rank: int
    uri: str
    label: str
    similarity: float


class Prediction(TypedDict):
    """Best candidate and acceptance decision, before reference-based scoring."""

    input_symptom: str
    mapped_symptom: str
    mapped_uri: str
    similarity: float
    is_match: bool
    candidates: NotRequired[list[Candidate]]
    mapping_margin: NotRequired[float | None]
    applied_threshold: NotRequired[float]
    decision: NotRequired[Literal["accepted", "abstained"]]
    decision_reason: NotRequired[str]


class EvaluationRecord(Prediction):
    """Prediction enriched with reference annotations and correctness flags."""

    group: Group
    annotation_status: AnnotationStatus
    expected_action: Literal["map", "reject"] | None
    expected_uri: str | None
    expected_label: str | None
    evaluated: bool
    top1_correct: bool | None
    decision_correct: bool | None
    outcome: NotRequired[Literal["CA", "WA", "AB"] | None]
    reference_rank_within_top_k: NotRequired[int | None]


class MetricStats(TypedDict):
    """Evaluation counters with derived rates added by ``finish_stats``."""

    total: int
    accepted: int
    pending_review: int
    evaluated: int
    map_cases: int
    reject_cases: int
    accepted_evaluated: int
    correct_top1: int
    correct_accepted: int
    correct_rejections: int
    false_acceptances_on_reject: int
    similarity_sum: float
    acceptance_rate: NotRequired[float | None]
    mean_similarity: NotRequired[float | None]
    top1_accuracy: NotRequired[float | None]
    correct_mapping_recall: NotRequired[float | None]
    accepted_mapping_precision: NotRequired[float | None]
    no_match_false_acceptance_rate: NotRequired[float | None]
    decision_accuracy: NotRequired[float | None]
    wrong_accepted: NotRequired[int]
    abstained_evaluated: NotRequired[int]
    accepted_error_rate: NotRequired[float | None]


class ScoringResult(TypedDict):
    """Per-group, per-annotation, and per-case views of the same evaluation."""

    summary: dict[str, MetricStats]
    summary_by_annotation_status: dict[str, MetricStats]
    matches: dict[str, list[EvaluationRecord]]
