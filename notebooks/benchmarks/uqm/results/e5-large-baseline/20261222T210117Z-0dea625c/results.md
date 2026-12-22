# UQM benchmark

Configuration `e5-large-baseline` · run `20261222T210117Z-0dea625c` · part `development` · rules `uqm-rules-v4` (Selected on development data)

Limits: borderline_acceptance 0.005, ambiguous_mapping_margin 0.005, absent_borderline_acceptance 0.02, absent_ambiguous_mapping_margin 0.03, small_relative_lead 0.15, few_matched_symptoms 3. Mapping run `e5-large-baseline/20261221T113845Z-5142921f`; cases fingerprint `6123e93f7a5b`.

Every disease counts equally within a scenario; case counts are not weighted.

## Answers behind each status (all cases)

| Status | Share of cases | Correct disease alone first | Correct disease tied first | Another disease first | No disease suggested |
|---|---:|---:|---:|---:|---:|
| Reliable | 29.5% | 100.0% | 0.0% | 0.0% | 0.0% |
| Uncertain | 25.1% | 80.1% | 0.0% | 19.9% | 0.0% |
| Cannot distinguish | 13.5% | 0.0% | 91.3% | 8.7% | 0.0% |
| Insufficient evidence | 31.9% | 0.0% | 0.0% | 0.0% | 100.0% |

## Cases with a single leading disease

Ties and missing answers are never marked Reliable by construction, so the figures below cover only the cases in which one disease leads alone (54.6% of all cases).

| Correct | Marked Reliable | Correct when Reliable | Correct answers marked Reliable | Incorrect answers marked Reliable |
|---:|---:|---:|---:|---:|
| 90.8% | 54.0% | 99.96% | 59.4% | 2 of 559 cases |

### Scenarios

| Wording | Symptoms given | Absent symptom | Diseases | Single leading disease | Correct | Marked Reliable | Correct when Reliable | Correct answers marked Reliable |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Label | All | None | 297 | 73.4% | 100.0% | 74.8% | 100.00% | 74.8% |
| Label | All | Competitor's | 224 | 79.9% | 100.0% | 88.3% | 100.00% | 88.3% |
| Label | One missing | None | 297 | 57.2% | 93.5% | 68.6% | 100.00% | 73.4% |
| Label | One missing | Competitor's | 224 | 72.6% | 93.4% | 72.1% | 100.00% | 77.2% |
| Synonym or paraphrase | All | None | 297 | 51.2% | 86.8% | 32.9% | 100.00% | 37.9% |
| Synonym or paraphrase | All | Competitor's | 224 | 55.4% | 80.6% | 29.0% | 100.00% | 36.0% |
| Synonym or paraphrase | One missing | None | 297 | 34.1% | 81.5% | 27.3% | 100.00% | 33.5% |
| Synonym or paraphrase | One missing | Competitor's | 224 | 40.4% | 80.3% | 26.0% | 98.94% | 32.1% |
| Spelling error | All | None | 297 | 52.5% | 92.3% | 46.8% | 100.00% | 50.7% |
| Spelling error | All | Competitor's | 224 | 60.3% | 89.6% | 49.6% | 100.00% | 55.4% |
| Spelling error | One missing | None | 297 | 37.8% | 87.4% | 40.6% | 99.76% | 46.3% |
| Spelling error | One missing | Competitor's | 224 | 47.4% | 86.1% | 40.8% | 100.00% | 47.3% |

### How often each check flags

| Check | Flagged cases | Flagged | Correct when flagged | Correct when passed |
|---|---:|---:|---:|---:|
| C1 Recognition | 2445 | 43.1% | 84.2% | 95.8% |
| C2 Mapping confidence | 1432 | 24.7% | 82.0% | 93.7% |
| C3 Polarity conflicts | 6 | 0.1% | 100.0% | 90.8% |
| C4 Lead | 729 | 12.3% | 72.1% | 93.4% |
| C5 Evidence amount | 1744 | 37.1% | 78.2% | 98.2% |
| C6 Exclusions | 4 | 0.0% | 100.0% | 90.8% |
| C7 Explained symptoms | 1706 | 29.2% | 79.9% | 95.3% |

### What does each check contribute?

| Checks used | Marked Reliable | Correct when Reliable | Incorrect answers marked Reliable (cases) | Correct answers marked Reliable |
|---|---:|---:|---:|---:|
| All seven checks | 54.0% | 99.96% | 2 | 59.4% |
| No checks (every single leading disease accepted) | 100.0% | 90.79% | 559 | 100.0% |
| Only C4 Lead and C5 Evidence amount | 55.7% | 99.56% | 17 | 61.1% |
| Without C1 Recognition | 54.9% | 99.90% | 7 | 60.4% |
| Without C2 Mapping confidence | 54.6% | 99.65% | 9 | 60.0% |
| Without C3 Polarity conflicts | 54.0% | 99.96% | 2 | 59.5% |
| Without C4 Lead | 59.4% | 99.39% | 31 | 65.1% |
| Without C5 Evidence amount | 81.5% | 95.92% | 151 | 86.1% |
| Without C6 Exclusions | 54.0% | 99.96% | 2 | 59.4% |
| Without C7 Explained symptoms | 54.0% | 99.96% | 2 | 59.4% |

## Mapping outcome per wording

| Wording | Expressions | Not recognised | Read as another concept |
|---|---:|---:|---:|
| Label | 14599 | 0.0% | 0.0% |
| Synonym or paraphrase | 14599 | 28.0% | 29.4% |
| Spelling error | 14599 | 42.7% | 6.7% |

The cases are derived from the knowledge graph, not from patients; the figures do not measure clinical correctness.
