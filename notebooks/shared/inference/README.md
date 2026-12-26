# Disease inference (stage 03)

**English** | [Srpski](README.sr.md) · [Back to shared code](../README.md)

Ranks the diseases by the patient's symptoms and rules out those that have a symptom the patient denies. Rare symptoms
weigh more than common ones. The score is not a probability.

| File | What it does |
|---|---|
| `graph.py`, `queries/` | Read the graph; the pipeline ranks diseases with the query `disease-inference.cyp` |
| `scoring.py` | The same rules in Python, ranks and ties |
| `report.py` | Tables of notebook 03 |
| `benchmark/` | Code of the [benchmark](../../benchmarks/disease-inference/README.md) |

The rules exist twice because the benchmark works without the database. Both versions were checked to give the same
result for every test case.
