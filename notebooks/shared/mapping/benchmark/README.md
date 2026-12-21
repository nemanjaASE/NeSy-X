# Semantic-mapping benchmark package

**English** | [Srpski](README.sr.md)

The notebooks of the [semantic-mapping benchmark](../../../benchmarks/semantic-mapping/README.md)
use the public interface of this package:

```python
from shared.mapping import benchmark as bench
from shared.mapping.benchmark import comparison_report, diagnostics, report, selective, threshold_report
```

The package `__init__.py` exposes the public API. General JSON, fingerprint and
run-identifier helpers come from `shared/files.py` and are re-exported for the notebooks.

| Module | Responsibility |
|---|---|
| `__init__.py` | Public notebook interface |
| `types.py` | Typed dictionary contracts for configurations, cases, predictions, and metrics |
| `protocol.py` | Group names, annotation states, selection criterion, and interpretation `NOTES` |
| `inputs.py` | Configuration and input validation, and implementation fingerprints |
| `models.py` | Pinned model loading, catalogue encoding, and prediction |
| `candidates.py` | Candidate validation and threshold-independent Recall@k |
| `selective.py` | cost-sensitive utility, empirical constraints, risk–coverage curves and linked exports |
| `report.py` | Mapping and threshold-policy reports using the shared presentation theme |
| `metrics.py` | Reference-based correctness and acceptance metrics |
| `thresholds.py` | Grouped splitting and development-only threshold selection |
| `runs.py` | Saved-run validation, discovery, and comparison |
| `exports.py` | Result metadata, Markdown reports, and exports |
| `../matching.py` | Shared text preparation, vector validation, and cosine mapping |
| `threshold_report.py` | Threshold report specifications using the shared presentation package |
| `diagnostics.py` | Descriptive acceptance/error analysis and figures |
| `comparison_report.py` | Comparison tables, figures, and presentation exports |

## Evaluation contracts

- Candidate correctness is reference-URI agreement. Acceptance uses
  `similarity >= threshold`; acceptance and correctness are separate decisions.
- Top-1 accuracy is independent of the acceptance threshold. Correct mapping
  recall requires both the correct candidate and acceptance. Accepted precision
  includes accepted rejection references in its pooled denominator.
- Undefined rates are represented by `None` in Python and `null` in JSON.
- Related cases are connected by reference URI or identical normalized input.
  Components stay together across development/test; EXACT and pending cases are
  controls. The development fraction applies to components, not individual rows.
- Legacy threshold selection in notebook 02 averages decision accuracy over SYNONYM, PARAPHRASE,
  TYPO, and NO_MATCH, giving each group equal weight. Ties use pooled accepted
  precision and then the higher threshold. Test outcomes do not select the threshold.
- Scores are not calibrated probabilities. This already inspected synthetic and
  ontology-derived dataset supports exploratory evaluation, not clinical validation.

## Editing and rerunning

Edit the implementation module for the responsibility being changed. For example,
edit `protocol.NOTES` to update interpretation text. Docstrings explain
function-specific inputs, outputs, exceptions, and side effects.

After editing implementation modules, restart the notebook kernel before continuing.
Reloading only the package does not reload its modules already cached by Python.
Existing saved predictions can still be loaded by the threshold and comparison
notebooks; source refactoring alone does not require another model inference run.

Type hints aid development; they do not replace runtime JSON validation.
Transformer imports remain local to model loading so that saved-score analysis
does not load the transformer stack.

## Provenance and output compatibility

New result exports fingerprint every package module, the shared file helpers and the semantic-mapping
helpers, rather than only the public interface. Diagnostic exports use the same
complete implementation manifest. Source edits, including documentation edits,
change implementation hashes.

Existing result files are not rewritten. Their earlier implementation fingerprints
remain valid records of those runs, and their predictions remain readable when
dataset, ontology, configuration, and reference consistency checks pass.

Export directories are not overwritten. File writes are sequential, so an interrupted
export may leave a partially populated directory.

## Candidate traces in 01 and threshold selection in 02

New source exports use schema 3.1. `predict_cases` retains the shared mapper's
top-k candidates, margin and applied decision fields; `score_predictions`
preserves them and consistently recomputes decision fields when rescoring.
`build_result` requires the actual matrix as `onto_vectors=onto_vectors` for the
embedding-index fingerprint. Optional configuration `top_k` defaults to 5.

Notebook 02 loads the predictions saved by notebook 01 and compares fixed, legacy c=0, cost-sensitive and empirically
constrained policies using development-only selection. See the [threshold-selection protocol](threshold-policies.md)
for equations, assumptions, limitations, rerunning and references. c=2 is an
experimental assumption. Undefined metrics and infeasible policies remain explicit.

Schema 3.0 source runs remain readable by notebooks 02/03. Their existing
top-1 scores support cost-sensitive threshold selection; candidate/margin metrics need a new inference run.
No existing source file, dataset, split or pipeline threshold is rewritten.

`comparison.py` validates saved multi-policy exports and computes common-case cross-model evidence. `runs.compare_runs` is its public compatibility entry point. Notebook 03 selects a named recorded policy and never searches for thresholds.
