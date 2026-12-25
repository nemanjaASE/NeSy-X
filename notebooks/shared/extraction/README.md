# Symptom extraction (stage 01)

**English** | [Srpski](README.sr.md)

A language model reads the patient's text and returns two lists: symptoms the
patient reports and symptoms the patient denies.

| File | Responsibility |
|---|---|
| `prompts/` | Three versions of the instructions: `thesis.md`, unchanged, and `revised.md`, each used with and without the same ten solved examples, and `extended.md`, the thesis version with one more rule and two more examples. |
| `answers.py` | Builds the request and reads the answer. An answer without valid JSON and both lists is unusable. |
| `extractor.py` | Sends one text to the model, with fixed settings, and returns the symptoms. Used by the pipeline and the benchmark. |
| `report.py` | Reports of pipeline notebook 01. |
| `benchmark/cases.py` | Loads the cases and accepted wordings and checks their fingerprints. |
| `benchmark/scoring.py` | Compares extracted with expected symptoms, including their polarity. |
| `benchmark/runs.py` | Runs one model on all cases and saves the answers. |
| `benchmark/comparison.py` | Orders the models, with bootstrap intervals and paired differences. |
| `benchmark/report.py` | Reports of the benchmark notebooks. |

The models are reached through `shared/ollama.py`. A failed call raises an error and is
never recorded as an empty answer.

How the cases were made and scored is described in the
[benchmark README](../../benchmarks/symptom-extraction/README.md). Pipeline notebook 01
uses this package with the model and the prompt chosen there.
