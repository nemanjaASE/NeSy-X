# UQM benchmark

**English** | [Srpski](README.sr.md) · [Back to benchmarks](../README.md)

**Question:** when the UQM marks a result as *Reliable*, is the result really correct?

## Result

Test part, cases with a single leading disease (2,707 cases, 223 of them incorrect):

| | |
|---|---:|
| Correct without the UQM | 92.34% |
| Correct when marked Reliable | **99.96%** |
| Incorrect answers marked Reliable | 2 of 223 |
| Correct answers marked Reliable | 61.1% |

![Main result of the UQM on the test part](../../../docs/assets/images/uqm-main-result.svg)

The UQM misses almost no errors, but it is cautious: it questions about 4 in 10 correct answers. Of all
3,984 test cases, 35.6% are marked Reliable.

This result is final. The rules (`uqm-rules-v4`) were fixed first, and the test part was then run once.
Details: [`results.md`](results/e5-large-baseline/20261222T210617Z-7605ff74/results.md).

## How it was tested

1. **Cases.** The symptoms of a known disease are given to the system, which should find that disease.
   They are written as ontology names, synonyms or with spelling errors; in some cases one symptom is
   left out or a denied symptom is added.
2. **Two parts.** 70% of the 424 diseases are used to choose the thresholds, 30% only for the final test.
3. **Threshold selection.** Reliable results must be correct at least 99% of the time in every wording.
   Among such settings, the one that marks the most correct answers Reliable is used.
4. **Set by judgement.** The threshold for a small lead (15%) and the thresholds for absent symptoms were
   set by hand, before the test part was used.

Percentages give every disease the same weight. Ties and cases without an answer are not in the table,
because they can never be marked Reliable.

## Notebooks

None of them needs the database or a model.

| Notebook | What it does |
|---|---|
| `00-build-cases` | Builds the cases. Run it once after cloning. |
| `01-uqm-benchmark` | Runs the UQM on one part and saves `results/`. **Do not run the test part again.** |
| `02-limit-selection` | Compares thresholds on the development part and saves `limit-selection/`. |

## Limitations

- Cases come from the knowledge graph, not from real patients.
- 440 of 864 diseases have only one symptom and cannot be tested.
- Spelling errors are artificial, and only 134 of 305 symptoms have a synonym or paraphrase.
- Contradictory symptoms (C3) and doubtful exclusions (C6) do not occur in the test part. Doubtful
  exclusions are checked separately in notebook 02, on cases chosen because the mapping is wrong.
- The mapping expressions had already been seen when the mapping thresholds were chosen.
