# Symptom extraction benchmark

**English** | [Srpski](README.sr.md)

[Back to benchmarks](../README.md)

## Purpose

The first stage of NeSy-X is a language model that reads the patient's text and lists the
symptoms the patient **reports** and those the patient **denies**. An error made here is
passed on to every later stage. This benchmark therefore answers two questions:

1. Which instructions (prompt) lead to the fewest errors?
2. Which of five local models should be used?

**Example.** *"My son has a cough. I have a fever, but my back doesn't hurt."*

| | Present | Denied |
|---|---|---|
| Expected | fever | backache |
| Extracted by a model | fever, **cough** | back pain |

The cough belongs to another person, so it is an error. *Back pain* is an accepted wording
of *backache*. Two of three extracted symptoms are correct and none is missed: F1 = 0.80.

## Data

| Set | Texts | Used for |
|---|---:|---|
| Model selection set | 160 | Choosing the prompt and the model |
| Final evaluation set | 100 | The reported result: one run, only with the chosen prompt and model |

The sets are separate because a result on the texts used for choosing would be too
favourable. Both contain simple complaints, denied symptoms, symptoms of other people or
from the past, longer accounts, and informal text with typing errors. The expected symptoms
are names from the Symptom Ontology (SYMP), assigned by written
[labelling rules](labelling-rules.md).

Of the 160 texts, 93 come from the test set of the master's thesis, written by a language model
under the author's supervision. The other 67 and the final evaluation set were written by an AI assistant that is not among the compared models.
They are not texts of real patients.

## Method

1. Every model answers every text with every prompt, under the same settings (temperature 0,
   fixed seed).
2. The extracted symptoms are compared with the expected ones. A symptom counts as correct
   only if it is also correctly marked as present or denied. Other wordings with the same
   meaning are accepted by [fixed rules](labelling-rules.md#scoring-rules).
3. F1, which combines missed and wrongly added symptoms, is computed for each text and averaged.
4. The 95% intervals are bootstrap intervals over the texts. A difference is called clear only
   if its interval, computed on the same texts, does not contain zero.

## Results on the model selection set

**Prompts** (average of five models)

| Prompt | Rules | Examples | F1 | F1 on other people's and past symptoms |
|---|---|---:|---:|---:|
| **`extended-12`** | Thesis, and one more: only the patient, only now | 12 | **0.911** | **0.768** |
| `revised-10` | Rewritten | 10 | 0.902 | 0.735 |
| `thesis-10` | Thesis, unchanged | 10 | 0.891 | 0.649 |
| `thesis-0` | Thesis | 0 | 0.887 | 0.645 |
| `revised-0` | Rewritten | 0 | 0.887 | 0.736 |

`extended-12` is clearly better than the thesis prompt (+0.021; 0.011 to 0.031).

**Models** (with `extended-12`)

| Model | F1 (95% interval) | Present and denied confused | Unusable answers | Compared with the first |
|---|---|---:|---:|---|
| **Gemma 4 12B** | **0.935** (0.908–0.960) | 0 | 0 | – |
| Qwen 3.5 9B | 0.928 (0.905–0.948) | 1 | 0 | No clear difference |
| Ministral 3 14B | 0.917 (0.885–0.945) | 1 | 0 | No clear difference |
| MedGemma 2 E4B | 0.903 (0.866–0.936) | 0 | 2 | Clearly lower |
| Granite 4.1 8B | 0.875 (0.836–0.909) | 1 | 0 | Clearly lower |

**Choice:** Gemma 4 12B with `extended-12`. Its lead over the next two models is not clear; it was
preferred because it also never confused present and denied symptoms.

## Final evaluation

Not run yet. A person with medical knowledge first reviews the 100 texts and their labels
([form](expert-review-form.xlsx), in Serbian). The prompt, the accepted wordings and the labels
are then fixed, and the chosen model is run once.

## Limitations

- The texts are synthetic and in English; the results do not show accuracy on real patients.
- The same AI assistant wrote the new texts, the chosen prompt's additions and the proposal of
  accepted wordings. The last two were written after it had seen errors on the model selection
  set, so the results on that set may be too favourable.
- The sets are too small to separate models of similar quality.
- The results are not comparable with the [test from the thesis](../../../docs/nlp-test.md), which
  used other models, labels and scoring.

## Running the benchmark

| Notebook | What does it do? |
|---|---|
| `01-run-models.ipynb` | Runs the models (Ollama) and saves their answers in `results/`. |
| `02-compare-prompts.ipynb` | Compares the prompts and saves the comparison in `comparisons/`. |
| `03-compare-models.ipynb` | Compares the models with the chosen prompt and shows their errors. |

Notebooks 02 and 03 read saved answers, so a change in scoring never requires running the models
again. The code is in [`shared/extraction/`](../../shared/extraction/README.md), all texts are in
[`cases-for-review.md`](cases-for-review.md), and the origin and every change of the data are recorded in
`datasets/dataset-manifest.json`.
