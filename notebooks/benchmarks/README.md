# Benchmarks

**English** | [Srpski](README.sr.md)

Each stage of the pipeline is tested separately on many cases.

| Benchmark | Question | Pipeline notebook |
|---|---|---|
| [Symptom extraction](symptom-extraction/README.md) | Which language model and prompt find symptoms best? | 01 |
| [Semantic mapping](semantic-mapping/README.md) | Which model links symptoms to the ontology best? | 02 |
| [Disease inference](disease-inference/README.md) | Is the right disease ranked first? | 03 |
| [UQM](uqm/README.md) | When a result is marked Reliable, is it correct? | 04 |
| [Explanation](explanation/README.md) | Which language model reports the UQM result faithfully? | 05 |

Each README starts with the question and shows the result. All tables are in the folders `results/` and
`comparisons/`. The code is in [`shared/`](../shared/README.md).
