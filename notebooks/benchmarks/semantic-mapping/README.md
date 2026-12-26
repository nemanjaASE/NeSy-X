# Semantic mapping benchmark

**English** | [Srpski](README.sr.md) · [Back to benchmarks](../README.md)

**Question:** which model best links the patient's words to the right symptom in the ontology?

## Result

**How often the right symptom is the most similar one**, test part ([details](comparisons/20261221T144841Z-1de5f311/comparison.md))

| Model | Spelling errors | Synonyms | Paraphrases |
|---|---:|---:|---:|
| **E5, as in the pipeline** | 93.2% | 29.5% | 54.9% |
| E5 with the prefix `query:` | **97.0%** | 37.2% | 60.8% |
| SapBERT | 85.9% | **44.9%** | **78.4%** |
| Harrier | 76.9% | 30.8% | 72.5% |
| MiniLM | 70.7% | 30.8% | 52.9% |
| PubMedBERT | 67.1% | 42.3% | 58.8% |

**The pipeline's model with the threshold 0.90**

| Group | Correct | Wrong | Not accepted |
|---|---:|---:|---:|
| Spelling errors (1,072) | 921 | 34 | 117 |
| Synonyms (78) | 23 | 48 | 7 |
| Paraphrases (51) | 21 | 13 | 17 |
| No matching symptom (17) | – | 1 | 16 |

The pipeline's model is good with spelling errors and weak with synonyms, where most accepted answers are wrong. No
model is best in every group. The UQM exists to notice such errors.

**Still to do:** 71 expressions written by the extraction model will be added after an
[expert review](expert-review-expressions.xlsx).

## How it was tested

- The ontology has 894 symptoms, and the test set 4,920 expressions ([dataset](datasets/README.md)).
- An expression is accepted if its similarity reaches the threshold. Otherwise it stays unmapped.
- For each model, notebook 02 chooses a threshold on 70% of the data and checks it on the other 30%. The pipeline uses
  0.90 (0.95 for denied symptoms), set by hand.

## Notebooks

| Notebook | What it does |
|---|---|
| `01-mapping-benchmark` | Runs one model. Repeat for each [configuration](configs/README.md). |
| `02-threshold-selection` | Chooses the threshold. Repeat for each configuration. |
| `03-compare-models` | Compares all models. |

The large result files are not stored in git. After cloning, run 01 and 02 for every configuration before notebook 03
or the UQM benchmark.

## Limitations

- Spelling errors are artificial, and an AI assistant wrote the paraphrases and the expressions without a match.
- No expert has reviewed the test set.
- The data had been inspected before they were split, so the test part is not fully independent.
