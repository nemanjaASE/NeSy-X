# Acceptance and error across thresholds

**Configuration:** `pubmedbert`  
**Source run:** `20261221T115521Z-82979e55`  
**Fixed threshold:** `0.9`  
**Selected policy:** Primary cost-sensitive (c=2)  
**Selected threshold:** 0.7571940439769886

## Definitions

- **acceptance_rate:** accepted / cases; the selective-prediction coverage, not disease-profile coverage.
- **accepted_error_rate:** wrong_accepted / accepted; null when no examples are accepted.
- **accepted_precision:** correct_accepted / accepted; null when no examples are accepted.
- **wrong_accepted:** accepted wrong reference URI, including every accepted NO_MATCH example.
- **no_match_false_acceptance_rate:** accepted NO_MATCH / all NO_MATCH; different denominator from accepted_error_rate.

## Development checkpoints

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.757194 | ALL_NON_EXACT | 1072 / 2808 | 934 | 138 | 38.18% | 12.87% |
| 0.757194 | SYNONYM | 65 / 165 | 33 | 32 | 39.39% | 49.23% |
| 0.757194 | PARAPHRASE | 23 / 100 | 22 | 1 | 23.00% | 4.35% |
| 0.757194 | TYPO | 984 / 2504 | 879 | 105 | 39.30% | 10.67% |
| 0.757194 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.850000 | ALL_NON_EXACT | 509 / 2808 | 478 | 31 | 18.13% | 6.09% |
| 0.850000 | SYNONYM | 31 / 165 | 17 | 14 | 18.79% | 45.16% |
| 0.850000 | PARAPHRASE | 3 / 100 | 3 | 0 | 3.00% | 0.00% |
| 0.850000 | TYPO | 475 / 2504 | 458 | 17 | 18.97% | 3.58% |
| 0.850000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.900000 | ALL_NON_EXACT | 281 / 2808 | 270 | 11 | 10.01% | 3.91% |
| 0.900000 | SYNONYM | 16 / 165 | 9 | 7 | 9.70% | 43.75% |
| 0.900000 | PARAPHRASE | 1 / 100 | 1 | 0 | 1.00% | 0.00% |
| 0.900000 | TYPO | 264 / 2504 | 260 | 4 | 10.54% | 1.52% |
| 0.900000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.950000 | ALL_NON_EXACT | 105 / 2808 | 103 | 2 | 3.74% | 1.90% |
| 0.950000 | SYNONYM | 3 / 165 | 2 | 1 | 1.82% | 33.33% |
| 0.950000 | PARAPHRASE | 0 / 100 | 0 | 0 | 0.00% | — |
| 0.950000 | TYPO | 102 / 2504 | 101 | 1 | 4.07% | 0.98% |
| 0.950000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |

## Development curves

![Development acceptance and error curves](development-threshold-diagnostics.png)

Only the score-varying threshold range and the displayed checkpoints are shown in threshold plots. The complete sweep, including boundary cutoffs, is exported in JSON and CSV. Missing risk at zero acceptance is not plotted as zero.

## Retrospective test: two fixed policies

### fixed

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.900000 | ALL_NON_EXACT | 104 / 1218 | 101 | 3 | 8.54% | 2.88% |
| 0.900000 | SYNONYM | 7 / 78 | 6 | 1 | 8.97% | 14.29% |
| 0.900000 | PARAPHRASE | 1 / 51 | 1 | 0 | 1.96% | 0.00% |
| 0.900000 | TYPO | 96 / 1072 | 94 | 2 | 8.96% | 2.08% |
| 0.900000 | NO_MATCH | 0 / 17 | 0 | 0 | 0.00% | — |

### development_selected

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.757194 | ALL_NON_EXACT | 457 / 1218 | 400 | 57 | 37.52% | 12.47% |
| 0.757194 | SYNONYM | 30 / 78 | 19 | 11 | 38.46% | 36.67% |
| 0.757194 | PARAPHRASE | 14 / 51 | 14 | 0 | 27.45% | 0.00% |
| 0.757194 | TYPO | 413 / 1072 | 367 | 46 | 38.53% | 11.14% |
| 0.757194 | NO_MATCH | 0 / 17 | 0 | 0 | 0.00% | — |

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
