# Symptom extraction (stage 01)

**English** | [Srpski](README.sr.md) · [Back to shared code](../README.md)

A language model reads the patient's text and returns two lists: symptoms the patient has and symptoms the patient
denies.

| File | What it does |
|---|---|
| `prompts/` | The instructions for the model. The pipeline uses `extended.md` with 12 examples. |
| `answers.py` | Writes the request and reads the answer |
| `extractor.py` | Sends one text to the model |
| `report.py` | Tables of notebook 01 |
| `benchmark/` | Code of the [benchmark](../../benchmarks/symptom-extraction/README.md) |

If the model fails or its answer cannot be read, this is reported as an error, never as "no symptoms".
