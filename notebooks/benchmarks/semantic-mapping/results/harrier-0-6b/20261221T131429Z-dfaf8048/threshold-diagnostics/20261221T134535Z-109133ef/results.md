# Acceptance and error across thresholds

**Configuration:** `harrier-0-6b`  
**Source run:** `20261221T131429Z-dfaf8048`  
**Fixed threshold:** `0.9`  
**Selected policy:** Primary cost-sensitive (c=2)  
**Selected threshold:** 0.8433538677296014

## Definitions

- **acceptance_rate:** accepted / cases; the selective-prediction coverage, not disease-profile coverage.
- **accepted_error_rate:** wrong_accepted / accepted; null when no examples are accepted.
- **accepted_precision:** correct_accepted / accepted; null when no examples are accepted.
- **wrong_accepted:** accepted wrong reference URI, including every accepted NO_MATCH example.
- **no_match_false_acceptance_rate:** accepted NO_MATCH / all NO_MATCH; different denominator from accepted_error_rate.

## Development checkpoints

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.843354 | ALL_NON_EXACT | 1394 / 2808 | 1275 | 119 | 49.64% | 8.54% |
| 0.843354 | SYNONYM | 44 / 165 | 24 | 20 | 26.67% | 45.45% |
| 0.843354 | PARAPHRASE | 43 / 100 | 38 | 5 | 43.00% | 11.63% |
| 0.843354 | TYPO | 1307 / 2504 | 1213 | 94 | 52.20% | 7.19% |
| 0.843354 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.850000 | ALL_NON_EXACT | 1217 / 2808 | 1132 | 85 | 43.34% | 6.98% |
| 0.850000 | SYNONYM | 32 / 165 | 19 | 13 | 19.39% | 40.62% |
| 0.850000 | PARAPHRASE | 36 / 100 | 32 | 4 | 36.00% | 11.11% |
| 0.850000 | TYPO | 1149 / 2504 | 1081 | 68 | 45.89% | 5.92% |
| 0.850000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.900000 | ALL_NON_EXACT | 37 / 2808 | 37 | 0 | 1.32% | 0.00% |
| 0.900000 | SYNONYM | 0 / 165 | 0 | 0 | 0.00% | — |
| 0.900000 | PARAPHRASE | 0 / 100 | 0 | 0 | 0.00% | — |
| 0.900000 | TYPO | 37 / 2504 | 37 | 0 | 1.48% | 0.00% |
| 0.900000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.950000 | ALL_NON_EXACT | 0 / 2808 | 0 | 0 | 0.00% | — |
| 0.950000 | SYNONYM | 0 / 165 | 0 | 0 | 0.00% | — |
| 0.950000 | PARAPHRASE | 0 / 100 | 0 | 0 | 0.00% | — |
| 0.950000 | TYPO | 0 / 2504 | 0 | 0 | 0.00% | — |
| 0.950000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |

## Development curves

![Development acceptance and error curves](development-threshold-diagnostics.png)

Only the score-varying threshold range and the displayed checkpoints are shown in threshold plots. The complete sweep, including boundary cutoffs, is exported in JSON and CSV. Missing risk at zero acceptance is not plotted as zero.

## Retrospective test: two fixed policies

### fixed

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.900000 | ALL_NON_EXACT | 21 / 1218 | 21 | 0 | 1.72% | 0.00% |
| 0.900000 | SYNONYM | 0 / 78 | 0 | 0 | 0.00% | — |
| 0.900000 | PARAPHRASE | 0 / 51 | 0 | 0 | 0.00% | — |
| 0.900000 | TYPO | 21 / 1072 | 21 | 0 | 1.96% | 0.00% |
| 0.900000 | NO_MATCH | 0 / 17 | 0 | 0 | 0.00% | — |

### development_selected

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.843354 | ALL_NON_EXACT | 637 / 1218 | 575 | 62 | 52.30% | 9.73% |
| 0.843354 | SYNONYM | 24 / 78 | 13 | 11 | 30.77% | 45.83% |
| 0.843354 | PARAPHRASE | 22 / 51 | 18 | 4 | 43.14% | 18.18% |
| 0.843354 | TYPO | 591 / 1072 | 544 | 47 | 55.13% | 7.95% |
| 0.843354 | NO_MATCH | 0 / 17 | 0 | 0 | 0.00% | — |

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
