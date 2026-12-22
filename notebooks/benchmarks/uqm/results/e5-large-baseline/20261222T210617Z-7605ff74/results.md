# UQM benchmark

Configuration `e5-large-baseline` · run `20261222T210617Z-7605ff74` · part `test` · rules `uqm-rules-v4` (Selected on development data)

Limits: borderline_acceptance 0.005, ambiguous_mapping_margin 0.005, absent_borderline_acceptance 0.02, absent_ambiguous_mapping_margin 0.03, small_relative_lead 0.15, few_matched_symptoms 3. Mapping run `e5-large-baseline/20261221T113845Z-5142921f`; cases fingerprint `6123e93f7a5b`.

Every disease counts equally within a scenario; case counts are not weighted.

## Answers behind each status (all cases)

| Status | Share of cases | Correct disease alone first | Correct disease tied first | Another disease first | No disease suggested |
|---|---:|---:|---:|---:|---:|
| Reliable | 35.6% | 100.0% | 0.0% | 0.0% | 0.0% |
| Uncertain | 27.5% | 82.5% | 0.0% | 17.5% | 0.0% |
| Cannot distinguish | 4.5% | 0.0% | 74.6% | 25.4% | 0.0% |
| Insufficient evidence | 32.3% | 0.0% | 0.0% | 0.0% | 100.0% |

## Cases with a single leading disease

Ties and missing answers are never marked Reliable by construction, so the figures below cover only the cases in which one disease leads alone (63.1% of all cases).

| Correct | Marked Reliable | Correct when Reliable | Correct answers marked Reliable | Incorrect answers marked Reliable |
|---:|---:|---:|---:|---:|
| 92.3% | 56.4% | 99.96% | 61.1% | 2 of 223 cases |

### Scenarios

| Wording | Symptoms given | Absent symptom | Diseases | Single leading disease | Correct | Marked Reliable | Correct when Reliable | Correct answers marked Reliable |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Label | All | None | 127 | 96.9% | 100.0% | 70.7% | 100.00% | 70.7% |
| Label | All | Competitor's | 109 | 96.3% | 100.0% | 81.0% | 100.00% | 81.0% |
| Label | One missing | None | 127 | 71.3% | 96.1% | 68.5% | 100.00% | 71.3% |
| Label | One missing | Competitor's | 109 | 78.4% | 95.9% | 72.7% | 100.00% | 75.8% |
| Synonym or paraphrase | All | None | 127 | 59.8% | 88.2% | 39.5% | 100.00% | 44.8% |
| Synonym or paraphrase | All | Competitor's | 109 | 53.2% | 87.9% | 51.7% | 100.00% | 58.8% |
| Synonym or paraphrase | One missing | None | 127 | 40.3% | 88.7% | 38.1% | 99.53% | 42.7% |
| Synonym or paraphrase | One missing | Competitor's | 109 | 43.8% | 86.8% | 39.2% | 99.51% | 45.0% |
| Spelling error | All | None | 127 | 66.1% | 85.7% | 42.9% | 100.00% | 50.0% |
| Spelling error | All | Competitor's | 109 | 60.6% | 89.4% | 45.5% | 100.00% | 50.8% |
| Spelling error | One missing | None | 127 | 42.5% | 87.6% | 40.9% | 100.00% | 46.7% |
| Spelling error | One missing | Competitor's | 109 | 48.8% | 85.5% | 41.3% | 100.00% | 48.3% |

### How often each check flags

| Check | Flagged cases | Flagged | Correct when flagged | Correct when passed |
|---|---:|---:|---:|---:|
| C1 Recognition | 1277 | 42.6% | 86.4% | 96.8% |
| C2 Mapping confidence | 705 | 23.5% | 78.3% | 96.7% |
| C3 Polarity conflicts | 0 | 0.0% | — | 92.3% |
| C4 Lead | 312 | 9.4% | 69.7% | 94.7% |
| C5 Evidence amount | 820 | 37.0% | 82.8% | 98.0% |
| C6 Exclusions | 0 | 0.0% | — | 92.3% |
| C7 Explained symptoms | 816 | 26.4% | 80.9% | 96.4% |

### What does each check contribute?

| Checks used | Marked Reliable | Correct when Reliable | Incorrect answers marked Reliable (cases) | Correct answers marked Reliable |
|---|---:|---:|---:|---:|
| All seven checks | 56.4% | 99.96% | 2 | 61.1% |
| No checks (every single leading disease accepted) | 100.0% | 92.34% | 223 | 100.0% |
| Only C4 Lead and C5 Evidence amount | 57.5% | 99.52% | 12 | 61.9% |
| Without C1 Recognition | 57.1% | 99.88% | 5 | 61.7% |
| Without C2 Mapping confidence | 56.8% | 99.67% | 6 | 61.3% |
| Without C3 Polarity conflicts | 56.4% | 99.96% | 2 | 61.1% |
| Without C4 Lead | 60.8% | 99.12% | 20 | 65.3% |
| Without C5 Evidence amount | 83.7% | 98.63% | 33 | 89.4% |
| Without C6 Exclusions | 56.4% | 99.96% | 2 | 61.1% |
| Without C7 Explained symptoms | 56.4% | 99.96% | 2 | 61.1% |

## Mapping outcome per wording

| Wording | Expressions | Not recognised | Read as another concept |
|---|---:|---:|---:|
| Label | 7045 | 0.0% | 0.0% |
| Synonym or paraphrase | 7045 | 30.6% | 27.3% |
| Spelling error | 7045 | 43.5% | 7.5% |

The cases are derived from the knowledge graph, not from patients; the figures do not measure clinical correctness.
