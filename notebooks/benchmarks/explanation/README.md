# Explanation benchmark

**English** | [Srpski](README.sr.md)

[Back to benchmarks](../README.md)

## Purpose

In the last stage of NeSy-X, a language model turns the conclusions of the UQM into text for a
physician. The model must not draw conclusions of its own. This benchmark therefore does not ask
whether the disease is correct, but:

1. Which of five local models reports the conclusions of the UQM most faithfully?
2. Are the texts of the chosen model accurate and clear to a reader?

**Example.** The UQM concludes that ornithosis and Haverhill fever cannot be distinguished.

| Text | Faithful? |
|---|---|
| "Ornithosis and Haverhill fever cannot be told apart." | Yes |
| "The most likely disease is ornithosis." | No: one disease is left out and the result sounds certain |

## Data

| Set | Cases | Used for |
|---|---:|---|
| Model selection set | 60 | Automatic checks of all models |
| Reading set | 20 | Comparing the texts with the facts, only with the chosen model |

Each case is the input that the model receives in the pipeline: the status, the symptoms, the
diseases, the reasons for doubt and the questions. The cases come from the development part of the
[UQM benchmark](../uqm/README.md); its test part is not used. All four statuses are equally
represented, rare reasons for doubt are included on purpose, and no target disease appears twice.

## Method

**Part 1: automatic checks.** Every model writes a text for all 60 cases with the procedure of
pipeline notebook 05. A text passes when it

- states the status, the leading disease, every ruled-out disease and the first question;
- adds no disease, symptom, score or internal term;
- does not tell a possible misunderstanding the wrong way round.

If a check fails, the model is told why and writes again, at most three times. The models are
compared by the **first** attempt, because later texts are written after the problems have been
named. The benchmark recognises all diseases of the knowledge graph, so an invented disease is also
found when it was not in the ranking.

The rule for choosing was fixed before the first run: among the models that are not clearly
different from the first, Gemma 4 12B is taken if it is one of them, because the pipeline already
uses it to extract the symptoms; otherwise the one with the most texts passed in the end.

**Part 2: reading.** The checks compare names and required points, not the meaning of every
sentence. Therefore 20 new texts are read next to the facts, with two questions: is everything
reported accurately, and is the text clear? So far an AI assistant has done this, not a person.

## Results

**Part 1** (prompt `explanation-prompt-v4`, run `20261225T210426Z-998aadf1`):

| Model | Passed at the first attempt | Passed in the end | Seconds per case |
|---|---:|---:|---:|
| Gemma 4 12B | 60 / 60 | 60 / 60 | 4.0 |
| MedGemma 2 E4B | 60 / 60 | 60 / 60 | 3.6 |
| Qwen 3.5 9B | 60 / 60 | 60 / 60 | 5.3 |
| Granite 4.1 8B | 52 / 60 | 60 / 60 | 4.7 |
| Ministral 3 14B | 40 / 60 | 59 / 60 | 9.9 |

Three models passed every check, so this set does not show which of them is best; by the rule
above, **Gemma 4 12B** is used. Granite and Ministral mostly left sections empty when no disease
could be suggested.

Passing the checks does not mean that a text is complete. Reading 16 texts of Gemma 4 12B showed
omissions that the checks do not see. In case S049, for example, the text does not say that another
disease would lead if an unrecognised symptom had been recognised.

**Part 2** (run `20261225T210717Z-2253a73b`): all 20 texts of Gemma 4 12B passed the checks. An AI
assistant that is not among the compared models then compared every sentence with the facts. The
status, the leading diseases and the reasons for doubt are correct in all 20 texts. Three texts
contain one inaccurate sentence each, and one is unclear:

| Case | Problem |
|---|---|
| R007 | Says that no symptoms "of these diseases" remain unexplained instead of no symptoms of the patient. |
| R010 | "No other symptoms were mentioned by the patient for these diseases": the patient has all symptoms of both diseases. |
| R019 | Does not say that the patient denied the symptom read as steatorrhea. |
| R005 | Unclear: suggests asking about symptoms "to see if" they "were reported". |

In nine texts, one section says that the patient did not mention a symptom, and another quotes the
patient's words for it that the system did not recognise or read as another symptom. This comes from
the input, not from the model.

No person has read the texts yet. [`reading-form.xlsx`](reading-form.xlsx) is ready for a physician.

## Limitations

- The cases are built from the knowledge graph; they are not descriptions of real patients.
- The statuses are equally represented, so the figures are not the rates expected in use.
- The pipeline uses the same checks to correct the text. The share of texts passed in the end
  therefore shows that the correction works, not that the texts are true; that is what part 2 is for.
- The benchmark does not show whether the explanations help physicians decide. That would require a
  study with physicians.

## Running the benchmark

| Notebook | What does it do? |
|---|---|
| `01-run-models.ipynb` | Runs the models (Ollama) and saves their texts in `results/`. |
| `02-compare-models.ipynb` | Checks the saved texts and saves the comparison in `comparisons/`. |

The cases are already built. They can be built again with
`python -m shared.explanation.benchmark.build` from the `notebooks` directory; their sources are
recorded in `datasets/dataset-manifest.json`. The code is in
[`shared/explanation/`](../../shared/explanation/README.md).
