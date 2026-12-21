# Semantic mapping experiments

**English** | [Srpski](README.sr.md)

[Back to benchmarks](../README.md)

The benchmark uses a frozen URI/label catalogue and recomputes both catalogue and input embeddings with the selected model. It does not use or overwrite Neo4j embeddings. The main pipeline remains independent.

## Current dataset revision

The active dataset contains 894 non-obsolete candidate concepts and 4,920 examples. It was derived from an earlier 1,019-concept / 5,045-example snapshot by removing the 125 obsolete concepts and their EXACT controls; development/test assignments and retained IDs are unchanged. See [dataset provenance and scope](datasets/README.md#active-catalogue-revision).

The large result files (`semantic-mapping-results.json`, `threshold-policies.json`, `threshold-diagnostics.json`, `development-curve.csv` and `development-threshold-diagnostics.svg`) are not stored in git. Run notebooks 01 and 02 for each configuration to regenerate them before running notebook 03 or the UQM benchmark. No reduced-catalogue holdout or new NO_MATCH subtypes have been created yet.

## Run order

1. Reload notebooks from disk after external edits, choose the existing project notebook environment, and restart the kernel.
2. In `01-mapping-benchmark.ipynb`, select `CONFIG_NAME` and run all cells. Available configurations: `e5-large-baseline`, `e5-large-query`, `minilm`, `pubmedbert`, `sapbert-xlmr-cls`, `harrier-0-6b`. Notebook 01 saves candidate evidence and fixed-threshold results; it performs no threshold optimization.
3. In `02-threshold-selection.ipynb`, select `CONFIG_NAME`, optionally pin `RUN_ID`, and record `THRESHOLD_OPTIONS`. Run all cells to select and analyze thresholds using saved predictions; no model reload is needed. `RUN_ID=None` selects the latest supported run before input validation.
4. Repeat steps 2–3 for the other configurations.
5. Run `03-compare-models.ipynb` to generate comparison tables. Use RUN_IDS and ANALYSIS_IDS to pin source and policy exports, and POLICY_NAME to select a common policy.

The first run may download pinned public model weights. `LOCAL_FILES_ONLY=True` prohibits downloads. No API credentials or Neo4j connection are required for these experiments. The notebook environment remains the one declared in `notebooks/pyproject.toml`.

## Layout

- `configs/`: one JSON configuration per model/preprocessing policy; [configuration guide](configs/README.md).
- `datasets/symptom-full-test.json`: active-catalogue expression dataset; see the versioned [dataset guide](datasets/README.md).
- `datasets/ontology-symptoms.json`: frozen URI/label catalogue, generated from the user's ontology export.
- `datasets/concept-split.json`: deterministic retrospective development/test/control assignments.
- `results/<configuration>/<run_id>/semantic-mapping-results.json`: full predictions and provenance.
- `results/<configuration>/<run_id>/results.md`: readable fixed-threshold report.
- `results/<configuration>/<run_id>/threshold-policies/<export_id>/`: policies, development/test results, AURC and risk–coverage evidence from notebook 02.
- `results/<configuration>/<run_id>/threshold-diagnostics/<export_id>/`: detailed diagnostics from notebook 02.
- `comparisons/<export_id>/`: JSON and Markdown comparison artifacts; [comparison guide](comparisons/README.md).

Notebook 01 writes schema 3.1, including the configuration snapshot, model revision, dataset and ontology fingerprints, runtime versions, and implementation fingerprints.

## Interpretation

Top-1 accuracy is independent of threshold. The same numerical threshold need not represent the same operating point across models. Report SYNONYM, PARAPHRASE, TYPO, and NO_MATCH separately; EXACT is an index control. Notebook 02 selects cost-sensitive policies by equal-group macro utility on development, retaining macro decision accuracy (c=0) as a reference and evaluating a separate empirically constrained policy. It is an experimental criterion, not a clinical safety requirement.

This dataset has already been inspected. The new grouped partition is retrospective and exploratory; it does not create a pristine test set or clinical validation. The groups join matching reference URIs and identical normalized input expressions, but broader semantic families have not been independently adjudicated. Keep these limitations when reporting results and obtain a new independently designed evaluation for final generalization claims.

For detailed data construction and result fields, see [datasets](datasets/README.md) and [results](results/README.md).

## Acceptance and error diagnostics

Notebook 02 also evaluates development-only acceptance/error curves and exports a separate `threshold-diagnostics/<export-id>/` folder under the source run. Inspect the fraction of inputs accepted, wrong accepted counts, and error among accepted, both pooled and by group. NO_MATCH false acceptance is shown separately. Empty accepted sets have undefined risk and precision.

The detailed diagnostics reuse the primary cost-sensitive threshold selected in notebook 02. Their test tables compare it with the fixed reference on identical examples. The main policy report contains all policies. Plot inspection does not constitute independent validation or statistical risk control. Full curves are available in JSON/CSV and the figure in PNG/SVG.

## Candidate evaluation and cost-sensitive threshold selection

Notebook 01 retains top-k URI candidates and margin, evaluates Recall@1/3/5 and
CA/WA/AB outcomes, and records the actual embedding-index identity and decision
provenance. Optional configuration `top_k` defaults to 5. The fixed source run
also has a styled `results.html` report.

Notebook 02's threshold-policy section selects cost-sensitive and empirically constrained thresholds on
development, then applies them unchanged to test. Linked JSON/Markdown/HTML and
PNG/SVG reports are saved under `results/<configuration>/<run_id>/threshold-policies/<export_id>/`.
The c=0 policy reproduces the legacy objective. c=2 is an assumed experimental
cost. Precision targets are empirical requirements, not confidence guarantees.

See [Threshold-selection methods and limitations](../../shared/mapping/benchmark/threshold-policies.md). Source schemas 3.0 and 3.1 remain readable. Notebook 03 reads threshold-policy exports, requires matching selection assumptions, and compares recorded thresholds on the same test examples. It also reports common-case top-k and paired AURC diagnostics. Old
scores support cost-sensitive threshold selection, but unavailable candidate/margin data require new inference.
