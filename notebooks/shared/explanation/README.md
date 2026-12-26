# Explanation (stage 05)

**English** | [Srpski](README.sr.md)

Turns the conclusions of the [UQM](../uqm/README.md) into plain text for a
physician with a large language model (LLM). Used by pipeline notebook
[`05-xai-llm.ipynb`](../../pipeline/execution/05-xai-llm.ipynb).

| Module | Responsibility |
|---|---|
| `brief.py` | What the LLM is told: the UQM result and the symptoms of the diseases it names. |
| `prompt.md` | The system prompt (`explanation-prompt-v4`). Versions 1 to 3 are kept in `pipeline/execution/tests/xai-llm-test/prompts`. |
| `generation.py` | Calls the LLM, returns the problems to it and builds the saved document. |
| `checks.py` | Compares the text with the brief. |
| `client.py` | Access to a local (Ollama) or cloud (Groq) model. |
| `report.py` | Reports of notebook 05. |
| `benchmark/` | Explanation benchmark: building the cases, runs, scoring, comparison and reports. |

## Who decides what

| Part | Source |
|---|---|
| Disease, alternatives, exclusions | Inference (stage 03) |
| Status, reasons for doubt, questions | UQM (stage 04) |
| The text | LLM |

In `explanation.json`, everything except `text` is copied by code. The brief leaves
out scores, similarities, thresholds and severities. Reasons are given as finished
sentences that say what the patient said and what the system understood.

## Checks

A text passes when all five sections are present; the status, the leading disease,
every ruled-out disease and the first question are mentioned; no other disease or
symptom of the ranking appears; a possible misunderstanding is not told the wrong way
round; and there are no scores, ratings of the reasons or internal terms. If a
check fails, the LLM is told why and writes again. A text that still fails is saved
with its problems and `passed: false`; it is not repaired or replaced.

## Limitations

- The checks compare names and required points. They do not prove that every
  sentence is true: a wrong statement about the right symptom can pass.
- Foreign diseases are recognised only if they occur in the inference result.
- Whether the texts report the conclusions of the UQM faithfully is measured in the
  [explanation benchmark](../../benchmarks/explanation/README.md).
