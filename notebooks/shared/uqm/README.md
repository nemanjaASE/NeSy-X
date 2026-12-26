# Uncertainty Quantification Module (UQM, stage 04)

**English** | [Srpski](README.sr.md) · [Back to shared code](../README.md)

Decides how far the result of one case can be trusted. It follows fixed rules, does not change the ranking and does not
calculate probabilities.

```python
from shared import uqm

result = uqm.assess(mapping_trace, inference_result)
```

## How it works

![The four UQM steps](../../../docs/assets/images/uqm-workflow.svg)

### 1. Check

| Check | Finds a problem when | Severity |
|---|---|---|
| C1 Recognition | A symptom was not recognised | Medium or Low* |
| C2 Mapping confidence | A symptom was accepted, but only just, or another concept is almost as close | Medium or Low* |
| C3 Polarity conflicts | The same symptom is both present and absent | High |
| C4 Lead | The first disease is only slightly ahead of the next | Medium |
| C5 Evidence amount | The first disease matches only a few symptoms | Medium |
| C6 Exclusions | A doubtful absent symptom ruled out a disease that would otherwise be first | High |
| C7 Explained symptoms | The first disease does not explain all symptoms | Low |

\* Medium if reading the symptom differently would change the first disease, Low if it would not. The UQM tests this by
ranking the diseases again with the other possible readings. If there is no single first disease, it stays Medium.

### 2. Grade

**High:** the suggested disease may be wrong. **Medium:** the suggestion is weaker than it looks. **Low:** worth knowing,
but no reason for doubt.

### 3. Decide

The first rule that applies sets the status:

1. No disease is suggested → **Insufficient evidence**
2. Several diseases share first place → **Cannot distinguish**
3. There is a High or Medium reason → **Uncertain**
4. Otherwise → **Reliable**

### 4. Ask

Suggests symptoms to ask about: those that separate similar diseases, those that would support the first disease, and
doubtful absent symptoms.

## Thresholds

Saved in `policy.json` (`uqm-rules-v4`). **They are final: the test result is valid only for these values.**

| Used by | Value | How it was set |
|---|---|---|
| C2, present symptoms | 0.005 above the threshold; 0.005 from the next concept | Selected on development data |
| C5 | Fewer than 3 symptoms | Selected on development data |
| C4 | 15% | By judgement, because the selection would switch the check off |
| C2 and C6, absent symptoms | 0.02 and 0.03 | By judgement; stricter, because a misread absent symptom can rule out the right disease |

They were selected in the [UQM benchmark](../../benchmarks/uqm/README.md) and depend on the mapping model.

## Files

| File | What it does |
|---|---|
| `policy.py`, `policy.json` | Thresholds |
| `documents.py`, `context.py` | Check and prepare the results of notebooks 02 and 03 |
| `checks.py`, `sensitivity.py` | Step 1, including the other possible readings |
| `reasons.py` | Step 2 |
| `assessment.py` | Step 3 and the main function `assess` |
| `follow_up.py` | Step 4 |
| `report.py` | Tables of notebook 04 |
| `benchmark/` | Code of the benchmark |

## Limitations

- An error is not noticed if all possible readings of a symptom are wrong.
- Only diseases that share at least two recognised symptoms with the patient are considered.
- Errors of the language model in notebook 01 are not assessed.
