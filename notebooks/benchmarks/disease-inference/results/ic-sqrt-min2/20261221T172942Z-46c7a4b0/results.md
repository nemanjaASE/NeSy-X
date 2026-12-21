# Disease inference benchmark

Configuration `ic-sqrt-min2` · run `20261221T172942Z-46c7a4b0` · data fingerprint `97901f6861b9`

## What happened in each test case

Every disease counts equally. When a disease has several test cases, each counts as a fraction: for a disease with four symptoms, each of its four 'one symptom missing' cases counts as a quarter.

| Scenario | Diseases | Test cases | Correct | Cannot decide | Wrong | No answer |
|---|---:|---:|---:|---:|---:|---:|
| All symptoms reported | 424 | 424 | 80.4% | 19.6% | 0.0% | 0.0% |
| One symptom missing | 424 | 1819 | 58.0% | 10.3% | 4.4% | 27.4% |
| Two symptoms missing | 308 | 4029 | 57.4% | 6.8% | 10.4% | 25.3% |

- **Correct:** The correct disease is the single top-ranked disease.
- **Cannot decide:** The correct disease is among several diseases with the same top score.
- **Wrong:** Another disease is ranked above the correct one, or the correct one is not ranked.
- **No answer:** The input does not match enough symptoms of any disease (insufficient evidence).

## Top-k: is the correct disease among the first k suggestions?

Diseases with the same score have no defined order, so each test case is answered 'Yes, certainly', 'Maybe' (depends only on the order of tied diseases) or 'No'. Each row adds up to 100%.

| Scenario | Top-k | Yes, certainly | Maybe | No |
|---|---|---:|---:|---:|
| All symptoms reported | Top-1 | 80.4% | 19.6% | 0.0% |
| All symptoms reported | Top-3 | 89.9% | 10.1% | 0.0% |
| All symptoms reported | Top-5 | 90.8% | 9.2% | 0.0% |
| One symptom missing | Top-1 | 58.0% | 10.3% | 31.7% |
| One symptom missing | Top-3 | 67.0% | 5.0% | 28.0% |
| One symptom missing | Top-5 | 70.4% | 2.2% | 27.4% |
| Two symptoms missing | Top-1 | 57.4% | 6.8% | 35.8% |
| Two symptoms missing | Top-3 | 68.6% | 2.3% | 29.1% |
| Two symptoms missing | Top-5 | 70.0% | 3.6% | 26.4% |

## Absent-symptom filter

1263 test cases: similar disease ruled out in 100.0%, correct disease kept in 100.0%.

## Notes

- Test cases are derived from the knowledge graph's own disease-symptom links; they measure the ranking rule under complete or reduced input, not clinical diagnostic accuracy.
- In the removal scenarios every symptom (or pair of symptoms) is removed once; each disease counts equally, so its test cases share one unit of weight.
- Tied diseases have identical scores and cannot be distinguished by this model; rank intervals make that explicit.
- No-answer cases are abstentions caused by min_match, not ranking errors.
- The exclusion test succeeds by construction and checks the filter logic, not robustness to wrong absent symptoms.
