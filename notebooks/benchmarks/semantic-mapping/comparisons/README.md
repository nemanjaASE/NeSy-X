# Model comparisons

**English** | [Srpski](README.sr.md)

[Back to semantic mapping](../README.md)

Notebook 01 saves mapping predictions. Notebook 02 saves threshold policies.
Notebook 03 compares those saved experiments without loading a model or
selecting a new threshold. Restart the kernel after updating shared modules.

## Select the experiments

- `CONFIG_NAMES`: at least two distinct configurations.
- `RUN_IDS`: optional source-run folder IDs keyed by configuration name.
- `ANALYSIS_IDS`: optional threshold-policy export folder IDs keyed by configuration name.
- `POLICY_NAME`: the common selected policy; defaults to `cost_sensitive_primary`.

Empty ID dictionaries select the latest supported source run and latest policy
export, followed by validation. Explicit IDs reproduce an exact comparison
without machine-specific paths. A missing pinned file raises an error; no older
export is silently substituted after a validation failure.

The selected policy may be `cost_sensitive_primary`, `legacy`, a recorded
`cost_sensitive_c_1` / `_4` / `_9` sensitivity policy, or `empirical_constraints`.
The source fixed threshold is retained as a separate reference.

## Comparable evidence

All runs must use the same dataset, catalogue, mapping protocol and fixed split.
Policy exports must match their source-file hash and development case IDs.
Selection assumptions must be identical across the selected exports, including
costs, constraints, group weighting, candidate rule and tie-breaking rules.
Different numerical thresholds are expected: each model has its own scores.

Test metrics are recomputed from saved predictions at the recorded thresholds.
Stored summary values do not substitute for rescoring. Missing analyses, missing
policies and infeasible constraints have distinct statuses. None triggers a
legacy-policy fallback, a zero score or an invented threshold.

The main tables and figures use the same retrospective test examples. Read
precision, correct mapping recall, coverage and risk together. CA/WA/AB counts
and NO_MATCH false acceptance are separate. EXACT controls and the full-dataset
appendix remain explicitly labeled.

Recall@1/3/5 is computed on common eligible mapping cases at each cutoff. AURC
uses only test cases with both similarity and margin available in every compared
configuration; this paired intersection may be smaller than the full test set.
Counts, exclusions and case-ID fingerprints are stored. AURC uses complete
equal-score blocks and a right-endpoint step sum. It is an area, not a
single-threshold error percentage. The pooled curve includes NO_MATCH.

## Export bundle

Each export creates a new directory with:

- `comparison.html`, `comparison.md`, `comparison.json` (schema 2.0).
- `comparison-metrics.csv`: full-precision rates and counts, labeled by scope and actual policy name.
- `comparison-policy-status.csv`: status, thresholds, cost, criterion and source/analysis provenance.
- `comparison-retrieval.csv`: common-case top-k results and eligibility counts.
- `comparison-aurc.csv`: paired similarity/margin AURCs and eligibility counts.
- `test-precision-recall-comparison`, `test-rejection-comparison`, and `test-aurc-comparison`, each as 300 dpi PNG and SVG.

JSON records source and analysis paths/hashes, common assumptions, exact cutoffs,
test case IDs and diagnostic eligibility IDs. Table rates are percentages; CSV
rates retain their raw 0–1 values. AURC remains a decimal area.

Existing exports remain unchanged. Historical `threshold-selection` files are
not read by the new comparison workflow: use `threshold-policies` from notebook
02. Existing schema 3.0 source scores remain usable for threshold metrics, while
missing candidates/margins are explicitly unavailable for the new diagnostics.

These are descriptive comparisons on previously inspected synthetic and
ontology-derived data. No confidence intervals, significance tests, calibrated
probabilities or independent clinical validation are implied.
