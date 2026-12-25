"""Shared evaluation protocol constants and report interpretation notes."""

PROTOCOL = "semantic-mapping-label-catalogue-v1"

GROUPS = ("EXACT", "SYNONYM", "PARAPHRASE", "TYPO", "NO_MATCH")

# Expressions written by the extraction model (pipeline stage 01). Like EXACT they are a
# control: reported separately and never used for choosing a threshold. Datasets without
# this group remain valid.
LLM_GROUP = "LLM"

SCORED = {
    "ontology_label_control",
    "synthetic_target_control",
    "ontology_synonym_reference",
    "assistant_annotated",
    "reviewed",
}

CRITERION = (
    "maximize development macro decision accuracy across "
    "SYNONYM/PARAPHRASE/TYPO/NO_MATCH; "
    "ties: accepted precision, then higher threshold"
)

NOTES = [
    (
        "**Correctness means agreement with the expected ontology concept.** "
        "A mapping is counted as correct when its predicted URI matches the "
        "reference URI in the dataset. This does not establish whether the "
        "system would make a correct clinical decision."
    ),
    (
        "**The dataset evaluates specific mapping tasks.** "
        "EXACT checks the retrieval of ontology labels, while TYPO checks "
        "robustness to spelling errors. These controls do not replace "
        "evaluation on independently collected patient data. The dataset "
        "has already been inspected during development, so these results "
        "should be treated as exploratory."
    ),
    (
        "**Expected answers have different sources.** "
        "SYNONYM references follow synonym relations recorded in the ontology. "
        "PARAPHRASE and NO_MATCH references were assigned by an AI assistant. "
        "Benchmark scores measure agreement with these annotations; they "
        "do not verify that the annotations themselves are correct."
    ),
    (
        "**Read each group separately.** "
        "The groups contain different numbers of examples. In pooled TOTAL "
        "results, larger groups contribute more than smaller ones. TYPO is "
        "the largest group, so strong spelling performance can conceal "
        "weaker synonym or paraphrase performance."
    ),
    (
        "**Similarity is not a probability of correctness.** "
        "A cosine similarity of 0.90 does not mean that a mapping has a 90% "
        "probability of being correct. The threshold determines whether "
        "to accept a candidate; its usefulness must be evaluated against "
        "the reference answers."
    ),
    (
        "**Keep related examples together when selecting a threshold.** "
        "Among examples eligible for development/test partitioning, "
        "expressions referring to the same concept should stay in the "
        "same partition. Otherwise, the threshold could be selected and "
        "evaluated using closely related examples, making the evaluation "
        "less independent."
    ),
]

# Paths are relative to shared/, covering package and compatibility modules.
IMPLEMENTATION_FILES = (
    "files.py",
    "paths.py",
    "mapping/matching.py",
    "mapping/trace.py",
    "mapping/benchmark/__init__.py",
    "mapping/benchmark/candidates.py",
    "mapping/benchmark/comparison.py",
    "mapping/benchmark/comparison_report.py",
    "mapping/benchmark/diagnostics.py",
    "mapping/benchmark/exports.py",
    "mapping/benchmark/inputs.py",
    "mapping/benchmark/metrics.py",
    "mapping/benchmark/models.py",
    "mapping/benchmark/protocol.py",
    "mapping/benchmark/report.py",
    "mapping/benchmark/runs.py",
    "mapping/benchmark/selective.py",
    "mapping/benchmark/threshold_report.py",
    "mapping/benchmark/thresholds.py",
    "mapping/benchmark/types.py",
    "presentation/__init__.py",
    "presentation/rendering.py",
    "presentation/styles.py",
    "presentation/types.py",
)
