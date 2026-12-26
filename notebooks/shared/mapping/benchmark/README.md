# Code of the semantic mapping benchmark

**English** | [Srpski](README.sr.md) · [Back to semantic mapping](../README.md)

| File | What it does |
|---|---|
| `inputs.py`, `types.py` | Load and check the configurations and test cases |
| `models.py` | Loads a model and maps all expressions |
| `candidates.py`, `metrics.py`, `protocol.py` | Compare the answers with the right ones |
| `thresholds.py`, `selective.py` | Split the data and choose the threshold ([method](threshold-policies.md)) |
| `diagnostics.py` | Accepted and wrong mappings at every threshold |
| `runs.py`, `comparison.py` | Find saved runs and compare the models |
| `exports.py` | Saves the results |
| `report.py`, `threshold_report.py`, `comparison_report.py` | Tables and figures of notebooks 01, 02 and 03 |

- A changed threshold or table does not require running the model again: notebooks 02 and 03 read saved results.
- Saved results are never overwritten.
- Every result records the fingerprints of the code and data that produced it.
