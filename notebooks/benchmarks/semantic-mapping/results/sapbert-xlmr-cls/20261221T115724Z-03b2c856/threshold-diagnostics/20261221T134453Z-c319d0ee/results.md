# Acceptance and error across thresholds

**Configuration:** `sapbert-xlmr-cls`  
**Source run:** `20261221T115724Z-03b2c856`  
**Fixed threshold:** `0.9`  
**Selected policy:** Primary cost-sensitive (c=2)  
**Selected threshold:** 0.7083772225643299

## Definitions

- **acceptance_rate:** accepted / cases; the selective-prediction coverage, not disease-profile coverage.
- **accepted_error_rate:** wrong_accepted / accepted; null when no examples are accepted.
- **accepted_precision:** correct_accepted / accepted; null when no examples are accepted.
- **wrong_accepted:** accepted wrong reference URI, including every accepted NO_MATCH example.
- **no_match_false_acceptance_rate:** accepted NO_MATCH / all NO_MATCH; different denominator from accepted_error_rate.

## Development checkpoints

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.708377 | ALL_NON_EXACT | 2104 / 2808 | 1945 | 159 | 74.93% | 7.56% |
| 0.708377 | SYNONYM | 117 / 165 | 77 | 40 | 70.91% | 34.19% |
| 0.708377 | PARAPHRASE | 75 / 100 | 63 | 12 | 75.00% | 16.00% |
| 0.708377 | TYPO | 1912 / 2504 | 1805 | 107 | 76.36% | 5.60% |
| 0.708377 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.850000 | ALL_NON_EXACT | 1265 / 2808 | 1234 | 31 | 45.05% | 2.45% |
| 0.850000 | SYNONYM | 56 / 165 | 41 | 15 | 33.94% | 26.79% |
| 0.850000 | PARAPHRASE | 27 / 100 | 27 | 0 | 27.00% | 0.00% |
| 0.850000 | TYPO | 1182 / 2504 | 1166 | 16 | 47.20% | 1.35% |
| 0.850000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.900000 | ALL_NON_EXACT | 925 / 2808 | 911 | 14 | 32.94% | 1.51% |
| 0.900000 | SYNONYM | 41 / 165 | 32 | 9 | 24.85% | 21.95% |
| 0.900000 | PARAPHRASE | 6 / 100 | 6 | 0 | 6.00% | 0.00% |
| 0.900000 | TYPO | 878 / 2504 | 873 | 5 | 35.06% | 0.57% |
| 0.900000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.950000 | ALL_NON_EXACT | 541 / 2808 | 538 | 3 | 19.27% | 0.55% |
| 0.950000 | SYNONYM | 21 / 165 | 18 | 3 | 12.73% | 14.29% |
| 0.950000 | PARAPHRASE | 2 / 100 | 2 | 0 | 2.00% | 0.00% |
| 0.950000 | TYPO | 518 / 2504 | 518 | 0 | 20.69% | 0.00% |
| 0.950000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |

## Development curves

![Development acceptance and error curves](development-threshold-diagnostics.png)

Only the score-varying threshold range and the displayed checkpoints are shown in threshold plots. The complete sweep, including boundary cutoffs, is exported in JSON and CSV. Missing risk at zero acceptance is not plotted as zero.

## Retrospective test: two fixed policies

### fixed

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.900000 | ALL_NON_EXACT | 391 / 1218 | 388 | 3 | 32.10% | 0.77% |
| 0.900000 | SYNONYM | 17 / 78 | 15 | 2 | 21.79% | 11.76% |
| 0.900000 | PARAPHRASE | 6 / 51 | 6 | 0 | 11.76% | 0.00% |
| 0.900000 | TYPO | 368 / 1072 | 367 | 1 | 34.33% | 0.27% |
| 0.900000 | NO_MATCH | 0 / 17 | 0 | 0 | 0.00% | — |

### development_selected

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.708377 | ALL_NON_EXACT | 931 / 1218 | 840 | 91 | 76.44% | 9.77% |
| 0.708377 | SYNONYM | 63 / 78 | 31 | 32 | 80.77% | 50.79% |
| 0.708377 | PARAPHRASE | 38 / 51 | 33 | 5 | 74.51% | 13.16% |
| 0.708377 | TYPO | 830 / 1072 | 776 | 54 | 77.43% | 6.51% |
| 0.708377 | NO_MATCH | 0 / 17 | 0 | 0 | 0.00% | — |

## Interpretation

- Development curves are descriptive. They do not select a new threshold or change the recorded selection objective.
- ALL_NON_EXACT pools the four evaluated groups, includes NO_MATCH, and is dominated by TYPO. Inspect groups separately.
- EXACT and pending references are excluded. References measure URI agreement, not independently established clinical correctness.
- An empty accepted set has undefined precision and risk, not perfect precision or zero risk.
- Any accepted NO_MATCH prediction is wrong, so its accepted error rate is 100% whenever acceptance is nonzero. Its false acceptance rate is plotted separately.
- Curve points are observed finite-sample rates without confidence bounds or clinical error guarantees. Very small accepted counts can look deceptively precise.
- Test results compare only the source run's fixed threshold and the recorded development-selected threshold. Do not retune using this comparison.
- The dataset and its results have already been inspected; this remains retrospective exploratory evaluation.

## Methodological context

- [El-Yaniv and Wiener (2010): selective classification and the risk-coverage trade-off](https://www.jmlr.org/papers/v11/el-yaniv10a.html)
- [Geifman and El-Yaniv (2017): Selective Classification for Deep Neural Networks](https://arxiv.org/abs/1705.08500)

These references motivate descriptive risk-coverage analysis. This implementation does not implement their statistical risk guarantees.
