# Disease inference benchmark

**English** | [Srpski](README.sr.md) · [Back to benchmarks](../README.md)

**Question:** when the system receives the symptoms of a known disease, does it rank that disease first?

## Result

| Symptoms given | Correct | Tied for first | Wrong | No answer |
|---|---:|---:|---:|---:|
| All | 80.4% | 19.6% | 0.0% | 0.0% |
| One missing | 58.0% | 10.3% | 4.4% | 27.4% |
| Two missing | 57.4% | 6.8% | 10.4% | 25.3% |

With all symptoms the system is never wrong, but one in five diseases shares first place with another disease.
When symptoms are missing, it more often gives no answer than a wrong one.

A symptom the patient denies ruled out the similar disease and kept the right one in all 1,263 cases. This only
shows that the rule works as written.

Details: [`results.md`](results/ic-sqrt-min2/20261221T172942Z-46c7a4b0/results.md).

## How it was tested

- All 424 diseases with at least two symptoms are tested. Diseases with one symptom are never suggested.
- Symptoms are left out one by one, and in pairs for diseases with three or more symptoms. Nothing is chosen at random.
- Every disease counts equally, no matter how many cases it has.
- **No answer** means that fewer than two symptoms match any disease.

## Notebooks

| Notebook | What it does |
|---|---|
| `00-export-snapshot` | Saves a copy of the graph and checks that the benchmark scores diseases exactly as the pipeline does. Needs Neo4j. Run it again only if the graph changes. |
| `01-inference-benchmark` | Ranks the diseases for every case and saves `results/`. |

## Limitations

- Cases come from the knowledge graph, not from real patients, so this is not diagnostic accuracy.
- The effect of a misread denied symptom is not tested here, but in the [UQM benchmark](../uqm/README.md).
