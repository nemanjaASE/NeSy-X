# Acceptance and error across thresholds

**Configuration:** `minilm`  
**Source run:** `20261221T115202Z-47e16321`  
**Fixed threshold:** `0.9`  
**Selected policy:** Primary cost-sensitive (c=2)  
**Selected threshold:** 0.782172425934195

## Definitions

- **acceptance_rate:** accepted / cases; the selective-prediction coverage, not disease-profile coverage.
- **accepted_error_rate:** wrong_accepted / accepted; null when no examples are accepted.
- **accepted_precision:** correct_accepted / accepted; null when no examples are accepted.
- **wrong_accepted:** accepted wrong reference URI, including every accepted NO_MATCH example.
- **no_match_false_acceptance_rate:** accepted NO_MATCH / all NO_MATCH; different denominator from accepted_error_rate.

## Development checkpoints

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.782172 | ALL_NON_EXACT | 994 / 2808 | 872 | 122 | 35.40% | 12.27% |
| 0.782172 | SYNONYM | 52 / 165 | 30 | 22 | 31.52% | 42.31% |
| 0.782172 | PARAPHRASE | 35 / 100 | 31 | 4 | 35.00% | 11.43% |
| 0.782172 | TYPO | 907 / 2504 | 811 | 96 | 36.22% | 10.58% |
| 0.782172 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.850000 | ALL_NON_EXACT | 611 / 2808 | 558 | 53 | 21.76% | 8.67% |
| 0.850000 | SYNONYM | 30 / 165 | 17 | 13 | 18.18% | 43.33% |
| 0.850000 | PARAPHRASE | 17 / 100 | 15 | 2 | 17.00% | 11.76% |
| 0.850000 | TYPO | 564 / 2504 | 526 | 38 | 22.52% | 6.74% |
| 0.850000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.900000 | ALL_NON_EXACT | 348 / 2808 | 323 | 25 | 12.39% | 7.18% |
| 0.900000 | SYNONYM | 12 / 165 | 7 | 5 | 7.27% | 41.67% |
| 0.900000 | PARAPHRASE | 5 / 100 | 5 | 0 | 5.00% | 0.00% |
| 0.900000 | TYPO | 331 / 2504 | 311 | 20 | 13.22% | 6.04% |
| 0.900000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.950000 | ALL_NON_EXACT | 149 / 2808 | 142 | 7 | 5.31% | 4.70% |
| 0.950000 | SYNONYM | 7 / 165 | 4 | 3 | 4.24% | 42.86% |
| 0.950000 | PARAPHRASE | 2 / 100 | 2 | 0 | 2.00% | 0.00% |
| 0.950000 | TYPO | 140 / 2504 | 136 | 4 | 5.59% | 2.86% |
| 0.950000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |

## Development curves

![Development acceptance and error curves](development-threshold-diagnostics.png)

Only the score-varying threshold range and the displayed checkpoints are shown in threshold plots. The complete sweep, including boundary cutoffs, is exported in JSON and CSV. Missing risk at zero acceptance is not plotted as zero.

## Retrospective test: two fixed policies

### fixed

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.900000 | ALL_NON_EXACT | 149 / 1218 | 143 | 6 | 12.23% | 4.03% |
| 0.900000 | SYNONYM | 9 / 78 | 8 | 1 | 11.54% | 11.11% |
| 0.900000 | PARAPHRASE | 2 / 51 | 2 | 0 | 3.92% | 0.00% |
| 0.900000 | TYPO | 138 / 1072 | 133 | 5 | 12.87% | 3.62% |
| 0.900000 | NO_MATCH | 0 / 17 | 0 | 0 | 0.00% | — |

### development_selected

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.782172 | ALL_NON_EXACT | 441 / 1218 | 381 | 60 | 36.21% | 13.61% |
| 0.782172 | SYNONYM | 26 / 78 | 14 | 12 | 33.33% | 46.15% |
| 0.782172 | PARAPHRASE | 23 / 51 | 21 | 2 | 45.10% | 8.70% |
| 0.782172 | TYPO | 392 / 1072 | 346 | 46 | 36.57% | 11.73% |
| 0.782172 | NO_MATCH | 0 / 17 | 0 | 0 | 0.00% | — |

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
