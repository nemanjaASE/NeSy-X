# Semantic mapping dataset

**English** | [Srpski](README.sr.md) · [Back to semantic mapping](../README.md)

4,920 expressions, each with the symptom it should be linked to, or none.

| Group | Cases | Development | Test | Where it comes from |
|---|---:|---:|---:|---|
| EXACT | 894 | – | – | Names from the ontology; only a control |
| SYNONYM | 243 | 165 | 78 | Synonyms listed in the Symptom Ontology |
| TYPO | 3,576 | 2,504 | 1,072 | Each name with four artificial errors: a deleted, repeated, swapped or replaced letter |
| PARAPHRASE | 151 | 100 | 51 | Written by an AI assistant |
| NO_MATCH | 56 | 39 | 17 | Written by an AI assistant; should be rejected |

## Files

| File | Content |
|---|---|
| `symptom-full-test.json` | The expressions: `input_text`, `group`, and `expected_uri` (empty for NO_MATCH) |
| `ontology-symptoms.json` | The 894 symptoms that can be chosen |
| `concept-split.json` | Which case is in the development or test part |
| `obsolete-exclusions.json` | The 125 obsolete symptoms that were removed |
| `dataset-manifest.json` | Fingerprints and counts |
| [`llm-expressions-for-review.md`](llm-expressions-for-review.md) | 71 expressions waiting for the expert review; not in the test set yet |

## Good to know

- Expressions for the same symptom are always in the same part.
- Obsolete symptoms were removed because they are not linked to any disease. The pipeline leaves them out too.
- No expert has reviewed the test set, and the data had been inspected before they were split.
