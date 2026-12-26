# Explanation benchmark

**English** | [Srpski](README.sr.md) · [Back to benchmarks](../README.md)

**Question:** which language model reports the result of the UQM most faithfully?

For example, if two diseases cannot be told apart, the text must not say that one of them is the most likely.

## Result

**Part 1: automatic checks** of 60 texts per model ([details](comparisons/selection/20261225T210426Z-998aadf1/comparison.md))

| Model | Passed at the first attempt | Passed in the end | Seconds per case |
|---|---:|---:|---:|
| **Gemma 4 12B** | 60 / 60 | 60 / 60 | 4.0 |
| MedGemma 2 E4B | 60 / 60 | 60 / 60 | 3.6 |
| Qwen 3.5 9B | 60 / 60 | 60 / 60 | 5.3 |
| Granite 4.1 8B | 52 / 60 | 60 / 60 | 4.7 |
| Ministral 3 14B | 40 / 60 | 59 / 60 | 9.9 |

The first three models are equally good here. **Gemma 4 12B** is used because the pipeline already uses it to
extract symptoms. This rule was fixed before the first run.

**Part 2: comparison with the facts** of 20 new texts by Gemma 4 12B. The status, the leading diseases and the
reasons for doubt are correct in all 20. Four texts have a smaller problem:

| Case | Problem |
|---|---|
| R005 | One unclear sentence about what to ask. |
| R007 | Says that no symptoms "of these diseases" remain unexplained, instead of no symptoms of the patient. |
| R010 | Says that the patient mentioned no other symptoms, although the patient has all symptoms of both diseases. |
| R019 | Does not say that the patient denied the symptom that was read as steatorrhea. |

In nine texts, one section says that a symptom was not mentioned, while another quotes the patient's words for it
that the system did not understand. This comes from the input, not from the model.

**An AI assistant, not a person, compared the texts.** [`reading-form.xlsx`](reading-form.xlsx) is ready for a
physician.

## How it was tested

- Each case is what the model receives in the pipeline. The cases come from the development part of the
  [UQM benchmark](../uqm/README.md), equally many for each status.
- A text passes if it states the status, the leading disease, every ruled-out disease and the first question, adds
  nothing of its own and does not swap what the patient said with what the system understood.
- If a text fails, the model is told why and writes again, with at most three attempts. Models are compared by the
  first one.

## Notebooks

| Notebook | What it does |
|---|---|
| `01-run-models` | Runs the models and saves their texts in `results/`. |
| `02-compare-models` | Checks the texts and saves the comparison in `comparisons/`. |

## Limitations

- Cases come from the knowledge graph, not from real patients.
- The checks do not see everything: in case S049 the text leaves out that another disease could lead.
- The benchmark does not show whether the explanations help physicians.
