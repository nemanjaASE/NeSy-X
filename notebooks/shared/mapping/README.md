# Semantic mapping (stage 02)

**English** | [Srpski](README.sr.md) · [Back to shared code](../README.md)

Links each symptom to the most similar concept in the ontology. If the similarity is below the threshold, the symptom
stays unmapped.

| File | What it does |
|---|---|
| `matching.py` | Prepares the text, finds the most similar concepts and decides whether to accept |
| `trace.py` | Records every decision ([format of the saved file](trace.md)) |
| `report.py` | Tables of notebook 02 |
| `benchmark/` | [Code](benchmark/README.md) of the [benchmark](../../benchmarks/semantic-mapping/README.md) |
