# Disease inference (stage 03)

**English** | [Srpski](README.sr.md)

Ranks candidate diseases from the accepted symptoms by IC-weighted matching and
rules out diseases that contain a symptom reported as absent. Used by pipeline
notebook [`03-inference-and-scoring.ipynb`](../../pipeline/execution/03-inference-and-scoring.ipynb)
and by the [disease-inference benchmark](../../benchmarks/disease-inference/README.md).

| Module | Responsibility |
|---|---|
| `scoring.py` | The scoring rules in Python (`score_profiles`), rank intervals and tie groups (`annotate_ranks`). Pure; no database access. |
| `graph.py` | Read-only Neo4j access: the pipeline query in `queries/disease-inference.cyp`, the number of diseases linked to each symptom, and symptom IC weights. |
| `report.py` | Reports of notebook 03: inputs, symptom links, ranked and excluded diseases, export. |
| `benchmark/` | Frozen snapshot of the graph, test scenarios, evaluation and reports. |

The pipeline scores with the Cypher query; the benchmark scores a frozen
snapshot with `scoring.score_profiles`. When the snapshot is exported, both are
run on every benchmark case and must agree.

Scores rank diseases; they are not probabilities. Diseases with equal scores
cannot be distinguished by the model, so every ranked disease carries a rank
interval and its tie group.
