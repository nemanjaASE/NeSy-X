# Disease inference experiments

**English** | [Srpski](README.sr.md)

[Back to benchmarks](../README.md)

This benchmark evaluates the symbolic-reasoning stage of NeSy-X: ranking
candidate diseases from IC-weighted symptom matches and ruling out diseases
that contain a symptom reported as absent. The single-case pipeline notebook
[`03-inference-and-scoring.ipynb`](../../pipeline/execution/03-inference-and-scoring.ipynb)
uses the same rules through `shared/inference/scoring.py`.

## Run order

1. `00-export-snapshot.ipynb` (needs Neo4j). Exports a frozen snapshot of all
   diseases with symptoms, all `Symptom` nodes and their IC weights. Every
   benchmark test case is scored by the pipeline Cypher query and by the Python
   scorer (in parallel sessions); the snapshot is saved only if both agree. Run
   it again only when the graph or the weights change; `OVERWRITE = False`
   protects an existing snapshot. The [UQM benchmark](../uqm/README.md) reads
   the same snapshot.
2. `01-inference-benchmark.ipynb` (no database). Evaluates the scenarios on the
   snapshot, shows the reports and saves a run.

## Layout

- `datasets/disease-profiles.json`: frozen snapshot (disease → symptom URIs, symptom labels and IC weights).
- `datasets/dataset-manifest.json`: snapshot fingerprint, profile statistics, pipeline query fingerprint and parity result.
- `configs/<name>.json`: `min_match`, reported Hit@k cutoffs, number of recorded top candidates and exclusion-scenario settings.
- `results/<config>/<run_id>/`: `inference-benchmark-results.json` and `results.md`. The JSON file is large and is not tracked in git; notebook 01 regenerates it.

The Cypher query used by the pipeline is `notebooks/shared/inference/queries/disease-inference.cyp`.

## Scenarios

Test cases are built directly from the snapshot. Every disease with at least
`min_match` symptoms is a target, and its own symptom list is the input.

| Scenario | Input for each disease |
|---|---|
| All symptoms reported (`full`) | Its complete symptom list; one test case per disease. |
| One symptom missing (`drop_1`) | Each symptom left out in turn; one test case per symptom. |
| Two symptoms missing (`drop_2`) | Each pair of symptoms left out in turn; diseases with three or more symptoms. |
| Absent-symptom filter (`exclusion`) | The full list plus one absent symptom that belongs only to a similar disease. |

No symptom is chosen arbitrarily, so results do not depend on the stored symptom
order. Every disease counts equally: its test cases share one unit of weight (for
a disease with four symptoms, each `drop_1` case counts as a quarter).

## Results and tied scores

Each test case falls into one of four categories: **Correct** (the correct
disease alone ranks first), **Cannot decide** (it shares the top score with
other diseases), **Wrong** (another disease ranks higher, or the correct one is
not ranked) and **No answer** (no disease matches `min_match` symptoms; a
deliberate abstention, not a ranking error).

Diseases with equal scores have no defined order. For Top-k (the correct disease
is among the first k suggestions) each test case is therefore answered **Yes,
certainly** (in every order of tied diseases), **Maybe** (only in some orders) or
**No**; the three shares add up to 100%. The JSON result stores them as
`pessimistic` (yes), `optimistic` (yes or maybe) and the average over random
orders (`expected`).

## Limitations

The scenarios are derived from the ontology profiles themselves, so they measure
ranking under ideal or reduced input, not clinical accuracy. The exclusion scenario
succeeds by construction: it checks the filter logic, not the effect of a wrong
or uncertain absent symptom. Scores rank diseases; they are not probabilities.
