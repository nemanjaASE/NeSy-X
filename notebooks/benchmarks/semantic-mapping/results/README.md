# Result exports

**English** | [Srpski](README.sr.md)

[Back to semantic mapping](../README.md)

New runs use `results/<configuration>/<run_id>/semantic-mapping-results.json` and `results.md`. Threshold analyses are saved beneath their source run.

## Schema 3.1 (legacy 3.0 remains readable)

| Field | Meaning |
|---|---|
| `schema_version` | Version of the result structure, not a model quality score. |
| `protocol_id` | Versioned mapping protocol: cosine top-1 against the fixed label catalogue. |
| `run_id`, `created_at` | Export identifier and UTC creation time, not inference duration. |
| `config_name`, `configuration` | Configuration directory name and a full snapshot of applied settings. |
| `configuration_sha256` | Fingerprint of the saved configuration snapshot. |
| `model`, `model_revision` | Model repository and exact pinned commit. |
| `threshold`, `threshold_operator` | Acceptance cutoff and inclusive `>=` operator; not a probability. |
| `test_file`, `test_file_sha256` | Dataset path and fingerprint of its exact bytes. |
| `ontology_file`, `ontology_file_sha256` | Fixed catalogue path and fingerprint of its exact bytes. |
| `ontology_count`, `case_count`, `counting_unit` | Candidate count and evaluated-expression count/unit. |
| `runtime` | Relevant package versions, execution device, and embedding dimension. |
| `implementation_sha256` | Fingerprints of the shared implementation manifest used by the run. |
| `summary`, `summary_by_annotation_status` | Raw counters and metric summaries by group and reference provenance. |
| `matches` | Predictions keyed by dataset case ID, with one record in each list. |
| `evaluation_notes` | Interpretation limits. |

Dataset `id` identifies one example (for example EXACT_001); `run_id` identifies an export. Compare case IDs together with the dataset hash. A hash identifies file contents, including formatting; it does not establish correctness of annotations. `schema_version` changes when the output structure changes and does not change merely because a filename, model, or threshold changes.

Per-case fields retain their previous meanings: `input_symptom`, `group`, `annotation_status`, reference `expected_action`/`expected_uri`/`expected_label`, predicted `mapped_uri`/`mapped_symptom`, `similarity`, acceptance `is_match`, eligibility `evaluated`, candidate correctness `top1_correct`, and final `decision_correct`. The selected candidate is preserved even when rejected. Accepted does not necessarily mean correct. Pending examples have null correctness and do not enter correctness metrics. `kind` is not generated.

## Threshold analysis and comparison

Threshold artifacts store their source-result hash, split fingerprint, selected threshold, exact criterion, full development curve, and development/test summaries. Comparisons refuse mismatched input fingerprints and require matching split/criterion for threshold-selected results. Fixed-threshold full-dataset tables and development-selected test-partition tables are separate. Display rounding is cosmetic; saved and applied thresholds retain full precision.

Schema 2.x results lack the frozen ontology provenance and are skipped by automatic multi-model comparison.

## Threshold diagnostic artifacts

`results/<configuration>/<run_id>/threshold-diagnostics/<export-id>/` contains:

- `threshold-diagnostics.json`: definitions, provenance, full development curves, table checkpoints, and fixed-policy comparisons.
- `development-curve.csv`: every evaluated development cutoff, with non-EXACT pooled and per-group counts/rates.
- `fixed-policy-comparison.csv`: the source fixed threshold and original development-selected threshold, evaluated on each partition.
- `development-threshold-diagnostics.png` and `.svg`: development acceptance/error and risk-coverage plots, with NO_MATCH false acceptance separately.
- `results.md`: readable definitions, counts, plots, comparison, and limitations.

`accepted_error_rate = wrong_accepted / accepted`, where wrong accepted includes accepted NO_MATCH cases. `acceptance_rate = accepted / cases`. A zero accepted count yields null precision and risk, not a perfect result. For NO_MATCH, error among accepted is always 100% when any case is accepted; false acceptance divides by all NO_MATCH cases instead. ALL_NON_EXACT includes NO_MATCH and remains dominated by TYPO. EXACT and pending cases are excluded.

The notebook 02 diagnostic report has its own schema and does not change historical result schemas or the selection objective. Display rounding never changes applied cutoffs. Diagnostic reference checkpoints never select thresholds; the test partition receives only the two previously fixed policies. The diagnostic checkpoints impose no additional precision constraint and provide no statistical or clinical guarantee.

## New candidate and provenance fields

| Field | Meaning |
|---|---|
| `decision_policy` | Actual fixed scalar threshold, inclusive operator and manual configuration source; applies to all expressions without polarity. |
| `retrieval` | Requested/retained k, score, deterministic tie policy and margin definition; margin does not decide acceptance. |
| `ontology` | Concept count, dimension, canonical URI/label hash, ordered URI/label/vector index hash and catalogue encoding provenance. |
| `input_encoder` | Observed encoder identity, runtime settings, prompts and pooling metadata when available. |
| `retrieval_evaluation` | Threshold-independent single-reference Recall@k with explicit eligible and missing-evidence counts. |
| `matches[id][0].candidates` | Ranked distinct URI/label/similarity alternatives, retained even after abstention. |
| `mapping_margin` | First cosine minus second cosine; null with fewer than two retained candidates. |
| `applied_threshold`, `decision`, `decision_reason` | Threshold actually used and the consistent accepted/abstained decision. |
| `outcome` | CA, WA or AB for evaluated references; null for pending references. NO_MATCH AB is correct rejection. |
| `reference_rank_within_top_k` | Reference position within retained candidates; null if absent, unscored or NO_MATCH. It is not a full-catalogue rank. |

Schema 3.0 loads without inventing these fields. Full new retrieval evaluation
requires rerunning inference. Changing only the analysis does not recreate top-2.

## Threshold policy analysis exports from notebook 02

`threshold-policies/<export_id>/` contains `threshold-policies.json`, `results.md`, `results.html`,
and `risk-coverage.png`/`.svg`. The JSON links the exact source run and split by
hash and stores assumptions, criterion IDs, candidate threshold rule, complete
development utility curve, policies, group/pooled outcomes and AURC data.

This analysis has its own schema 1.0. It does not change the fixed policy recorded
in the source result. A secondary empirical constraint can be `infeasible`; no
fallback is silently applied. Precision/risk with zero accepted references are
null. All thresholds are saved with full precision. See the [threshold-selection protocol](../../../shared/mapping/benchmark/threshold-policies.md).

## Visual AURC summary

The cost-sensitive threshold selection report displays paired horizontal bars above a compact table: blue orders
expressions by top-1 similarity; orange orders them by the top-1 minus top-2
margin. A smaller AURC is better when the same cases are evaluated. Test is
shown first, while development is expandable. Both plots use the same scale.
Unavailable values are labelled explicitly, not drawn as zero.

The HTML embeds both images. Markdown uses the exported `aurc-comparison-test`
and `aurc-comparison-development` PNG files; SVG counterparts support vector
export. The risk–coverage plots remain available for detailed interpretation.
These presentation changes do not modify the analysis JSON or its metrics.

Notebook 01 writes the source predictions and fixed-threshold reports. Notebook 02 writes policy analyses and diagnostics. New diagnostic schema 1.1 records `selected_policy_name`, `selected_policy_label`, the exact `selection_criterion`, and `source_analysis_sha256`; it also exports `results.html`. Existing source results and historical analyses are preserved.
