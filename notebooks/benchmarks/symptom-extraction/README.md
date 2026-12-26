# Symptom extraction benchmark

**English** | [Srpski](README.sr.md) · [Back to benchmarks](../README.md)

**Question:** which language model and which prompt best find the symptoms that a patient has and those that the
patient denies?

**Example:** *"My son has a cough. I have a fever, but my back doesn't hurt."* The right answer is: fever present,
backache denied. The cough belongs to someone else.

## Result

**Prompts**, average of five models ([details](comparisons/selection/20261225T083209Z-28b40fd7/prompt-comparison.md))

| Prompt | Rules | Examples | F1 |
|---|---|---:|---:|
| **`extended-12`** | Thesis, plus "only the patient, only now" | 12 | **0.911** |
| `revised-10` | Rewritten | 10 | 0.902 |
| `thesis-10` | Thesis | 10 | 0.891 |
| `thesis-0` | Thesis | 0 | 0.887 |
| `revised-0` | Rewritten | 0 | 0.887 |

**Models**, with `extended-12` ([details](comparisons/selection/20261225T083215Z-1e22d932/comparison.md))

| Model | F1 (95% interval) | Present and denied confused | Compared with the first |
|---|---|---:|---|
| **Gemma 4 12B** | **0.935** (0.908–0.960) | 0 | – |
| Qwen 3.5 9B | 0.928 (0.905–0.948) | 1 | No clear difference |
| Ministral 3 14B | 0.917 (0.885–0.945) | 1 | No clear difference |
| MedGemma 2 E4B | 0.903 (0.866–0.936) | 0 | Clearly lower |
| Granite 4.1 8B | 0.875 (0.836–0.909) | 1 | Clearly lower |

F1 is 1 when every symptom is found and nothing is added. **Gemma 4 12B with `extended-12` is used**: it has the
highest F1 and never confused present and denied symptoms.

**The final result is still missing.** A person with medical knowledge first reviews the 100 final texts
([form](expert-review-form.xlsx), in Serbian). The chosen model is then run on them once.

## How it was tested

| Texts | Number | Used for |
|---|---:|---|
| Model selection set | 160 | Choosing the prompt and the model |
| Final evaluation set | 100 | The final result, run once |

- 93 of the 160 texts come from the master's thesis, where a language model wrote them under the author's supervision.
  An AI assistant that is not among the compared models wrote the rest.
- The expected symptoms are names from the Symptom Ontology, assigned by [written rules](labelling-rules.md). Other
  correct wordings are accepted.
- All models have the same settings. A difference is clear only if its 95% interval does not include zero.

## Notebooks

| Notebook | What it does |
|---|---|
| `01-run-models` | Runs the models and saves their answers in `results/`. |
| `02-compare-prompts` | Compares the prompts. |
| `03-compare-models` | Compares the models with the chosen prompt. |

All texts are in [`cases-for-review.md`](cases-for-review.md).

## Limitations

- The texts are synthetic and in English, not from real patients.
- The added prompt rule and the list of accepted wordings were written after seeing errors on the 160 texts, so the
  results on them may be too good. That is why the final set is separate.
- Results are not comparable with the [test in the thesis](../../../docs/nlp-test.md).
