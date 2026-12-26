# Explanation (stage 05)

**English** | [Srpski](README.sr.md) · [Back to shared code](../README.md)

A language model writes the result of the [UQM](../uqm/README.md) in plain language. It writes only the text: the disease
comes from stage 03, and the status, the reasons for doubt and the questions come from stage 04.

| File | What it does |
|---|---|
| `brief.py` | Prepares what the model receives, without scores or thresholds |
| `prompt.md` | Instructions for the model (`explanation-prompt-v4`) |
| `generation.py` | Asks for the text and returns it for correction if a check fails |
| `checks.py` | Checks the text |
| `client.py` | Connects to a local (Ollama) or cloud (Groq) model |
| `report.py` | Tables of notebook 05 |
| `benchmark/` | Code of the [benchmark](../../benchmarks/explanation/README.md); `python -m shared.explanation.benchmark.build` builds its cases |

A text that still fails after the last attempt is saved with `passed: false` and must not be used.

The checks compare names and required points. They do not prove that every sentence is true.
