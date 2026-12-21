# Acceptance and error across thresholds

**Configuration:** `e5-large-baseline`  
**Source run:** `20261221T113845Z-5142921f`  
**Fixed threshold:** `0.9`  
**Selected policy:** Primary cost-sensitive (c=2)  
**Selected threshold:** 0.9350116819841807

## Definitions

- **acceptance_rate:** accepted / cases; the selective-prediction coverage, not disease-profile coverage.
- **accepted_error_rate:** wrong_accepted / accepted; null when no examples are accepted.
- **accepted_precision:** correct_accepted / accepted; null when no examples are accepted.
- **wrong_accepted:** accepted wrong reference URI, including every accepted NO_MATCH example.
- **no_match_false_acceptance_rate:** accepted NO_MATCH / all NO_MATCH; different denominator from accepted_error_rate.

## Development checkpoints

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.850000 | ALL_NON_EXACT | 2762 / 2808 | 2416 | 346 | 98.36% | 12.53% |
| 0.850000 | SYNONYM | 161 / 165 | 54 | 107 | 97.58% | 66.46% |
| 0.850000 | PARAPHRASE | 98 / 100 | 54 | 44 | 98.00% | 44.90% |
| 0.850000 | TYPO | 2485 / 2504 | 2308 | 177 | 99.24% | 7.12% |
| 0.850000 | NO_MATCH | 18 / 39 | 0 | 18 | 46.15% | 100.00% |
| 0.900000 | ALL_NON_EXACT | 2397 / 2808 | 2218 | 179 | 85.36% | 7.47% |
| 0.900000 | SYNONYM | 134 / 165 | 50 | 84 | 81.21% | 62.69% |
| 0.900000 | PARAPHRASE | 58 / 100 | 40 | 18 | 58.00% | 31.03% |
| 0.900000 | TYPO | 2205 / 2504 | 2128 | 77 | 88.06% | 3.49% |
| 0.900000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.935012 | ALL_NON_EXACT | 1666 / 2808 | 1623 | 43 | 59.33% | 2.58% |
| 0.935012 | SYNONYM | 68 / 165 | 44 | 24 | 41.21% | 35.29% |
| 0.935012 | PARAPHRASE | 10 / 100 | 9 | 1 | 10.00% | 10.00% |
| 0.935012 | TYPO | 1588 / 2504 | 1570 | 18 | 63.42% | 1.13% |
| 0.935012 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.950000 | ALL_NON_EXACT | 1308 / 2808 | 1288 | 20 | 46.58% | 1.53% |
| 0.950000 | SYNONYM | 41 / 165 | 29 | 12 | 24.85% | 29.27% |
| 0.950000 | PARAPHRASE | 3 / 100 | 3 | 0 | 3.00% | 0.00% |
| 0.950000 | TYPO | 1264 / 2504 | 1256 | 8 | 50.48% | 0.63% |
| 0.950000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |

## Development curves

![Development acceptance and error curves](development-threshold-diagnostics.png)

Only the score-varying threshold range and the displayed checkpoints are shown in threshold plots. The complete sweep, including boundary cutoffs, is exported in JSON and CSV. Missing risk at zero acceptance is not plotted as zero.

## Retrospective test: two fixed policies

### fixed

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.900000 | ALL_NON_EXACT | 1061 / 1218 | 965 | 96 | 87.11% | 9.05% |
| 0.900000 | SYNONYM | 71 / 78 | 23 | 48 | 91.03% | 67.61% |
| 0.900000 | PARAPHRASE | 34 / 51 | 21 | 13 | 66.67% | 38.24% |
| 0.900000 | TYPO | 955 / 1072 | 921 | 34 | 89.09% | 3.56% |
| 0.900000 | NO_MATCH | 1 / 17 | 0 | 1 | 5.88% | 100.00% |

### development_selected

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.935012 | ALL_NON_EXACT | 751 / 1218 | 725 | 26 | 61.66% | 3.46% |
| 0.935012 | SYNONYM | 32 / 78 | 18 | 14 | 41.03% | 43.75% |
| 0.935012 | PARAPHRASE | 4 / 51 | 4 | 0 | 7.84% | 0.00% |
| 0.935012 | TYPO | 715 / 1072 | 703 | 12 | 66.70% | 1.68% |
| 0.935012 | NO_MATCH | 0 / 17 | 0 | 0 | 0.00% | — |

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
