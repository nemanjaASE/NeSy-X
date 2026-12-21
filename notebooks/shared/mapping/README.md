# Semantic mapping (stage 02)

**English** | [Srpski](README.sr.md)

Maps symptom expressions to ontology concepts by cosine similarity and records
every decision with its provenance. Used by pipeline notebook
[`02-semantic-mapping.ipynb`](../../pipeline/execution/02-semantic-mapping.ipynb)
and by the [semantic-mapping benchmark](../../benchmarks/semantic-mapping/README.md).

| Module | Responsibility |
|---|---|
| `matching.py` | Prepare findings, validate vectors, rank candidates and apply the acceptance rule; the obsolete-label filter. |
| `trace.py` | Describe the decision policy, the catalogue and index identity, and the input encoder ([trace format](trace.md)). |
| `report.py` | Reports of notebook 02 in the shared presentation style. |
| `benchmark/` | The semantic-mapping benchmark ([module map](benchmark/README.md)). |

## Reports of notebook 02

| Function | Question answered |
|---|---|
| `configuration_html` | Which encoder, policy and paths are configured? |
| `case_input_html` | Which expressions and polarities were supplied? |
| `prepared_findings_html` | What remains after lexical deduplication? |
| `ontology_html` | Which catalogue and stored vector index were loaded? |
| `encoder_html` | Which input encoder and text preparation were observed? |
| `candidates_html` | What ranked first, was it accepted, and what were the alternatives? |
| `inference_html` | Which concepts are prepared for inference, and what remains unresolved? |
| `export_html` | Where were the two linked artifacts saved? |

The report functions return HTML; they do not change records, select
thresholds, load models, query the database or write files. Similarities and
margins are shown to six decimals without changing the values used for
decisions. An em dash denotes an unavailable or inapplicable value.
