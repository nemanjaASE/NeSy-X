# UQM limit selection

Configuration `e5-large-baseline` · run `20261222T205510Z-c0acb3e6` · part `development` · current rules `uqm-rules-v3`

Criterion: among 525 settings, those correct at least 99.0% of the time when Reliable in every wording; of these, the one marking the most correct answers Reliable. Fixed beforehand: C4 lead at 15%.

## Current and selected limits

| Limits | C2 threshold | C2 margin | C4 lead | C5 symptoms | Correct when Reliable | Lowest of the three wordings | Incorrect answers marked Reliable (cases) | Correct answers marked Reliable |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Current | 0.02 | 0.03 | 20% | 3 | 99.99% | 99.93% | 1 | 52.3% |
| Selected | 0.005 | 0.005 | 15% | 3 | 99.96% | 99.82% | 2 | 59.4% |
| No limit fixed | 0.005 | 0.005 | 0% | 3 | 99.39% | 99.10% | 31 | 65.1% |

## Other requirements

| Required precision | C2 threshold | C2 margin | C4 lead | C5 symptoms | Correct when Reliable | Lowest of the three wordings | Incorrect answers marked Reliable (cases) | Correct answers marked Reliable |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 95.0% | 0.005 | 0.02 | 15% | 2 | 97.93% | 97.03% | 79 | 79.7% |
| 98.0% | 0.005 | 0.005 | 15% | 3 | 99.96% | 99.82% | 2 | 59.4% |
| 99.0% | 0.005 | 0.005 | 15% | 3 | 99.96% | 99.82% | 2 | 59.4% |
| 99.5% | 0.005 | 0.005 | 15% | 3 | 99.96% | 99.82% | 2 | 59.4% |

## One limit changed at a time

| Limit | Value | Correct when Reliable | Lowest of the three wordings | Incorrect answers marked Reliable (cases) | Correct answers marked Reliable |
|---|---:|---:|---:|---:|---:|
| C2 threshold | 0.005 (selected) | 99.96% | 99.82% | 2 | 59.4% |
| C2 threshold | 0.01 | 99.96% | 99.82% | 2 | 59.0% |
| C2 threshold | 0.015 | 99.96% | 99.82% | 2 | 58.7% |
| C2 threshold | 0.02 | 99.96% | 99.82% | 2 | 58.2% |
| C2 threshold | 0.03 | 99.99% | 99.95% | 1 | 57.6% |
| C2 margin | 0.005 (selected) | 99.96% | 99.82% | 2 | 59.4% |
| C2 margin | 0.01 | 99.96% | 99.82% | 2 | 59.0% |
| C2 margin | 0.02 | 99.99% | 99.95% | 1 | 57.8% |
| C2 margin | 0.03 | 99.99% | 99.94% | 1 | 56.5% |
| C2 margin | 0.04 | 99.99% | 99.94% | 1 | 54.5% |
| C4 lead | 0% | 99.39% | 99.10% | 31 | 65.1% |
| C4 lead | 5% | 99.48% | 99.32% | 25 | 64.0% |
| C4 lead | 10% | 99.61% | 99.43% | 16 | 62.7% |
| C4 lead | 15% (selected) | 99.96% | 99.82% | 2 | 59.4% |
| C4 lead | 20% | 99.96% | 99.81% | 2 | 54.8% |
| C4 lead | 25% | 99.99% | 99.94% | 1 | 50.4% |
| C4 lead | 30% | 99.98% | 99.93% | 1 | 43.6% |
| C5 symptoms | 2 | 95.92% | 92.36% | 151 | 86.1% |
| C5 symptoms | 3 (selected) | 99.96% | 99.82% | 2 | 59.4% |
| C5 symptoms | 4 | 99.98% | 99.91% | 1 | 40.2% |

## Diseases left out (5 rounds)

| Wording | Correct when Reliable | Incorrect answers marked Reliable (cases) | Correct answers marked Reliable |
|---|---:|---:|---:|
| Label | 100.00% | 0 | 78.4% |
| Synonym or paraphrase | 99.82% | 1 | 35.4% |
| Spelling error | 99.95% | 1 | 50.3% |
| All | 99.96% | 2 | 59.4% |

## Misread absent symptoms (stress cases)

| Absent threshold | Symptom also reported | Limits | Expressions | Wrong leaders | Flagged by C2 | Flagged by C3 | Flagged by C6 | Marked Reliable |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.95 | Yes | Current | 6 | 21 | 21 | 21 | 21 | 0 |
| 0.95 | No | Current | 6 | 21 | 21 | 0 | 19 | 0 |
| 0.95 | Yes | Selected | 6 | 21 | 21 | 21 | 21 | 0 |
| 0.95 | No | Selected | 6 | 21 | 21 | 0 | 19 | 0 |
| 0.95 | Yes | Selected, also for absent | 6 | 21 | 17 | 21 | 17 | 0 |
| 0.95 | No | Selected, also for absent | 6 | 21 | 17 | 0 | 16 | 1 |
| 0.90 | Yes | Current | 76 | 323 | 305 | 323 | 305 | 0 |
| 0.90 | No | Current | 76 | 323 | 305 | 0 | 282 | 2 |
| 0.90 | Yes | Selected | 76 | 323 | 305 | 323 | 305 | 0 |
| 0.90 | No | Selected | 76 | 323 | 305 | 0 | 282 | 4 |
| 0.90 | Yes | Selected, also for absent | 76 | 323 | 133 | 323 | 133 | 0 |
| 0.90 | No | Selected, also for absent | 76 | 323 | 133 | 0 | 123 | 40 |

## Notes

- Selected at the edge of the values tried: C2 threshold, C2 margin. These cases alone do not show where the best value lies.
- Only development cases with a single leading disease are used; the limits cannot change the status of the others.
- In these cases a denied symptom never rules out the target disease, so they cannot be used to select the limits for absent symptoms. The stress cases test those limits separately.
- The stress cases are chosen because the mapping fails; they do not show how often this happens.
- Some of these expressions are near-synonyms of the symptom they are read as (e.g. breathing difficulty and breathing problems), so not every reading is a clinical error.
