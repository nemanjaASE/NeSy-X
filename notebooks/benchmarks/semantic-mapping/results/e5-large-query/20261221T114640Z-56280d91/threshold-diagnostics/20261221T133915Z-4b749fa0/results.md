# Acceptance and error across thresholds

**Configuration:** `e5-large-query`  
**Source run:** `20261221T114640Z-56280d91`  
**Fixed threshold:** `0.9`  
**Selected policy:** Primary cost-sensitive (c=2)  
**Selected threshold:** 0.9277448758437576

## Definitions

- **acceptance_rate:** accepted / cases; the selective-prediction coverage, not disease-profile coverage.
- **accepted_error_rate:** wrong_accepted / accepted; null when no examples are accepted.
- **accepted_precision:** correct_accepted / accepted; null when no examples are accepted.
- **wrong_accepted:** accepted wrong reference URI, including every accepted NO_MATCH example.
- **no_match_false_acceptance_rate:** accepted NO_MATCH / all NO_MATCH; different denominator from accepted_error_rate.

## Development checkpoints

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.850000 | ALL_NON_EXACT | 2762 / 2808 | 2525 | 237 | 98.36% | 8.58% |
| 0.850000 | SYNONYM | 161 / 165 | 58 | 103 | 97.58% | 63.98% |
| 0.850000 | PARAPHRASE | 100 / 100 | 68 | 32 | 100.00% | 32.00% |
| 0.850000 | TYPO | 2490 / 2504 | 2399 | 91 | 99.44% | 3.65% |
| 0.850000 | NO_MATCH | 11 / 39 | 0 | 11 | 28.21% | 100.00% |
| 0.900000 | ALL_NON_EXACT | 2409 / 2808 | 2259 | 150 | 85.79% | 6.23% |
| 0.900000 | SYNONYM | 129 / 165 | 56 | 73 | 78.18% | 56.59% |
| 0.900000 | PARAPHRASE | 80 / 100 | 61 | 19 | 80.00% | 23.75% |
| 0.900000 | TYPO | 2199 / 2504 | 2142 | 57 | 87.82% | 2.59% |
| 0.900000 | NO_MATCH | 1 / 39 | 0 | 1 | 2.56% | 100.00% |
| 0.927745 | ALL_NON_EXACT | 1875 / 2808 | 1817 | 58 | 66.77% | 3.09% |
| 0.927745 | SYNONYM | 83 / 165 | 48 | 35 | 50.30% | 42.17% |
| 0.927745 | PARAPHRASE | 49 / 100 | 44 | 5 | 49.00% | 10.20% |
| 0.927745 | TYPO | 1743 / 2504 | 1725 | 18 | 69.61% | 1.03% |
| 0.927745 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |
| 0.950000 | ALL_NON_EXACT | 1348 / 2808 | 1325 | 23 | 48.01% | 1.71% |
| 0.950000 | SYNONYM | 48 / 165 | 33 | 15 | 29.09% | 31.25% |
| 0.950000 | PARAPHRASE | 22 / 100 | 21 | 1 | 22.00% | 4.55% |
| 0.950000 | TYPO | 1278 / 2504 | 1271 | 7 | 51.04% | 0.55% |
| 0.950000 | NO_MATCH | 0 / 39 | 0 | 0 | 0.00% | — |

## Development curves

![Development acceptance and error curves](development-threshold-diagnostics.png)

Only the score-varying threshold range and the displayed checkpoints are shown in threshold plots. The complete sweep, including boundary cutoffs, is exported in JSON and CSV. Missing risk at zero acceptance is not plotted as zero.

## Retrospective test: two fixed policies

### fixed

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.900000 | ALL_NON_EXACT | 1056 / 1218 | 985 | 71 | 86.70% | 6.72% |
| 0.900000 | SYNONYM | 64 / 78 | 27 | 37 | 82.05% | 57.81% |
| 0.900000 | PARAPHRASE | 44 / 51 | 29 | 15 | 86.27% | 34.09% |
| 0.900000 | TYPO | 947 / 1072 | 929 | 18 | 88.34% | 1.90% |
| 0.900000 | NO_MATCH | 1 / 17 | 0 | 1 | 5.88% | 100.00% |

### development_selected

| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |
|---:|---|---:|---:|---:|---:|---:|
| 0.927745 | ALL_NON_EXACT | 821 / 1218 | 795 | 26 | 67.41% | 3.17% |
| 0.927745 | SYNONYM | 38 / 78 | 21 | 17 | 48.72% | 44.74% |
| 0.927745 | PARAPHRASE | 26 / 51 | 23 | 3 | 50.98% | 11.54% |
| 0.927745 | TYPO | 757 / 1072 | 751 | 6 | 70.62% | 0.79% |
| 0.927745 | NO_MATCH | 0 / 17 | 0 | 0 | 0.00% | — |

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
