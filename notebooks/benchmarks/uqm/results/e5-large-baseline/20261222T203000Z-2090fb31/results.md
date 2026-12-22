# UQM benchmark

Configuration `e5-large-baseline` · run `20261222T203000Z-2090fb31` · part `development` · rules `uqm-rules-v3` (provisional)

Limits: borderline_acceptance 0.02, ambiguous_mapping_margin 0.03, small_relative_lead 0.2, few_matched_symptoms 3. Mapping run `e5-large-baseline/20261221T113845Z-5142921f`; cases fingerprint `6123e93f7a5b`.

Every disease counts equally within a scenario; case counts are not weighted.

## Answers behind each status (all cases)

| Status | Share of cases | Correct disease alone first | Correct disease tied first | Another disease first | No disease suggested |
|---|---:|---:|---:|---:|---:|
| Reliable | 25.9% | 100.0% | 0.0% | 0.0% | 0.0% |
| Uncertain | 28.7% | 82.5% | 0.0% | 17.5% | 0.0% |
| Cannot distinguish | 13.5% | 0.0% | 91.3% | 8.7% | 0.0% |
| Insufficient evidence | 31.9% | 0.0% | 0.0% | 0.0% | 100.0% |

## Cases with a single leading disease

Ties and missing answers are never marked Reliable by construction, so the figures below cover only the cases in which one disease leads alone (54.6% of all cases).

| Correct | Marked Reliable | Correct when Reliable | Correct answers marked Reliable | Incorrect answers marked Reliable |
|---:|---:|---:|---:|---:|
| 90.8% | 47.5% | 99.99% | 52.3% | 1 of 559 cases |

### Scenarios

| Wording | Symptoms given | Absent symptom | Diseases | Single leading disease | Correct | Marked Reliable | Correct when Reliable | Correct answers marked Reliable |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Label | All | None | 297 | 73.4% | 100.0% | 68.8% | 100.00% | 68.8% |
| Label | All | Competitor's | 224 | 79.9% | 100.0% | 82.7% | 100.00% | 82.7% |
| Label | One missing | None | 297 | 57.2% | 93.5% | 62.7% | 100.00% | 67.0% |
| Label | One missing | Competitor's | 224 | 72.6% | 93.4% | 68.4% | 100.00% | 73.2% |
| Synonym or paraphrase | All | None | 297 | 51.2% | 86.8% | 28.9% | 100.00% | 33.3% |
| Synonym or paraphrase | All | Competitor's | 224 | 55.4% | 80.6% | 27.4% | 100.00% | 34.0% |
| Synonym or paraphrase | One missing | None | 297 | 34.1% | 81.5% | 25.2% | 100.00% | 30.9% |
| Synonym or paraphrase | One missing | Competitor's | 224 | 40.4% | 80.3% | 22.9% | 100.00% | 28.5% |
| Spelling error | All | None | 297 | 52.5% | 92.3% | 34.6% | 100.00% | 37.5% |
| Spelling error | All | Competitor's | 224 | 60.3% | 89.6% | 34.8% | 100.00% | 38.8% |
| Spelling error | One missing | None | 297 | 37.8% | 87.4% | 32.0% | 99.69% | 36.5% |
| Spelling error | One missing | Competitor's | 224 | 47.4% | 86.1% | 31.6% | 100.00% | 36.7% |

### How often each check flags

| Check | Flagged cases | Flagged | Correct when flagged | Correct when passed |
|---|---:|---:|---:|---:|
| C1 Recognition | 2445 | 43.1% | 84.2% | 95.8% |
| C2 Mapping confidence | 2736 | 50.2% | 85.5% | 96.2% |
| C3 Polarity conflicts | 6 | 0.1% | 100.0% | 90.8% |
| C4 Lead | 1128 | 20.7% | 71.6% | 95.8% |
| C5 Evidence amount | 1744 | 37.1% | 78.2% | 98.2% |
| C6 Exclusions | 4 | 0.0% | 100.0% | 90.8% |
| C7 Explained symptoms | 1706 | 29.2% | 79.9% | 95.3% |

### What does each check contribute?

| Checks used | Marked Reliable | Correct when Reliable | Incorrect answers marked Reliable (cases) | Correct answers marked Reliable |
|---|---:|---:|---:|---:|
| All seven checks | 47.5% | 99.99% | 1 | 52.3% |
| No checks (every single leading disease accepted) | 100.0% | 90.79% | 559 | 100.0% |
| Only C4 Lead and C5 Evidence amount | 51.3% | 99.59% | 12 | 56.3% |
| Without C1 Recognition | 48.2% | 99.97% | 2 | 53.1% |
| Without C2 Mapping confidence | 50.3% | 99.64% | 8 | 55.2% |
| Without C3 Polarity conflicts | 47.6% | 99.99% | 1 | 52.4% |
| Without C4 Lead | 55.3% | 99.46% | 25 | 60.6% |
| Without C5 Evidence amount | 63.2% | 99.00% | 33 | 68.9% |
| Without C6 Exclusions | 47.5% | 99.99% | 1 | 52.3% |
| Without C7 Explained symptoms | 47.5% | 99.99% | 1 | 52.3% |

## Mapping outcome per wording

| Wording | Expressions | Not recognised | Read as another concept |
|---|---:|---:|---:|
| Label | 14599 | 0.0% | 0.0% |
| Synonym or paraphrase | 14599 | 28.0% | 29.4% |
| Spelling error | 14599 | 42.7% | 6.7% |

The cases are derived from the knowledge graph, not from patients; the figures do not measure clinical correctness.
