# Threshold policy analysis

Configuration: `minilm`

Policies were selected on development only. Evaluation is retrospective and exploratory.

Parameters: `{'primary_cost': 2.0, 'costs': [0.0, 1.0, 2.0, 4.0, 9.0], 'precision_target': 0.95, 'max_no_match_false_acceptance': 0.05, 'min_accepted_per_mapping_group': 20}`

## Development

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 12.39% | 92.82% | 7.18% | 0.00% |
| Legacy (c=0) | selected | 0.5584850180450049 | 80.20% | 75.22% | 24.78% | 10.26% |
| Cost-sensitive (c=1) | selected | 0.6881570621749339 | 56.55% | 80.98% | 19.02% | 0.00% |
| Cost-sensitive (c=2) · primary | selected | 0.782172425934195 | 35.40% | 87.73% | 12.27% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.8643050940361418 | 18.55% | 92.71% | 7.29% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.9878957644368349 | 0.85% | 100.00% | 0.00% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 165 | 7 | 5 | 153 | 58.33% | 4.24% | 41.67% |
| Fixed reference | PARAPHRASE | 100 | 5 | 0 | 95 | 100.00% | 5.00% | 0.00% |
| Fixed reference | TYPO | 2504 | 311 | 20 | 2173 | 93.96% | 12.42% | 6.04% |
| Fixed reference | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Legacy (c=0) | SYNONYM | 165 | 44 | 88 | 33 | 33.33% | 26.67% | 66.67% |
| Legacy (c=0) | PARAPHRASE | 100 | 63 | 27 | 10 | 70.00% | 63.00% | 30.00% |
| Legacy (c=0) | TYPO | 2504 | 1587 | 439 | 478 | 78.33% | 63.38% | 21.67% |
| Legacy (c=0) | NO_MATCH | 39 | 0 | 4 | 35 | 0.00% | — | 100.00% |
| Cost-sensitive (c=1) | SYNONYM | 165 | 39 | 52 | 74 | 42.86% | 23.64% | 57.14% |
| Cost-sensitive (c=1) | PARAPHRASE | 100 | 49 | 9 | 42 | 84.48% | 49.00% | 15.52% |
| Cost-sensitive (c=1) | TYPO | 2504 | 1198 | 241 | 1065 | 83.25% | 47.84% | 16.75% |
| Cost-sensitive (c=1) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=2) · primary | SYNONYM | 165 | 30 | 22 | 113 | 57.69% | 18.18% | 42.31% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 100 | 31 | 4 | 65 | 88.57% | 31.00% | 11.43% |
| Cost-sensitive (c=2) · primary | TYPO | 2504 | 811 | 96 | 1597 | 89.42% | 32.39% | 10.58% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 165 | 13 | 9 | 143 | 59.09% | 7.88% | 40.91% |
| Cost-sensitive (c=4) | PARAPHRASE | 100 | 12 | 1 | 87 | 92.31% | 12.00% | 7.69% |
| Cost-sensitive (c=4) | TYPO | 2504 | 458 | 28 | 2018 | 94.24% | 18.29% | 5.76% |
| Cost-sensitive (c=4) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 165 | 0 | 0 | 165 | — | 0.00% | — |
| Cost-sensitive (c=9) | PARAPHRASE | 100 | 0 | 0 | 100 | — | 0.00% | — |
| Cost-sensitive (c=9) | TYPO | 2504 | 24 | 0 | 2480 | 100.00% | 0.96% | 0.00% |
| Cost-sensitive (c=9) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
## Test

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 12.23% | 95.97% | 4.03% | 0.00% |
| Legacy (c=0) | selected | 0.5584850180450049 | 80.46% | 73.27% | 26.73% | 11.76% |
| Cost-sensitive (c=1) | selected | 0.6881570621749339 | 57.47% | 80.00% | 20.00% | 5.88% |
| Cost-sensitive (c=2) · primary | selected | 0.782172425934195 | 36.21% | 86.39% | 13.61% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.8643050940361418 | 18.72% | 93.42% | 6.58% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.9878957644368349 | 1.07% | 100.00% | 0.00% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 78 | 8 | 1 | 69 | 88.89% | 10.26% | 11.11% |
| Fixed reference | PARAPHRASE | 51 | 2 | 0 | 49 | 100.00% | 3.92% | 0.00% |
| Fixed reference | TYPO | 1072 | 133 | 5 | 934 | 96.38% | 12.41% | 3.62% |
| Fixed reference | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Legacy (c=0) | SYNONYM | 78 | 23 | 35 | 20 | 39.66% | 29.49% | 60.34% |
| Legacy (c=0) | PARAPHRASE | 51 | 27 | 21 | 3 | 56.25% | 52.94% | 43.75% |
| Legacy (c=0) | TYPO | 1072 | 668 | 204 | 200 | 76.61% | 62.31% | 23.39% |
| Legacy (c=0) | NO_MATCH | 17 | 0 | 2 | 15 | 0.00% | — | 100.00% |
| Cost-sensitive (c=1) | SYNONYM | 78 | 18 | 22 | 38 | 45.00% | 23.08% | 55.00% |
| Cost-sensitive (c=1) | PARAPHRASE | 51 | 25 | 10 | 16 | 71.43% | 49.02% | 28.57% |
| Cost-sensitive (c=1) | TYPO | 1072 | 517 | 107 | 448 | 82.85% | 48.23% | 17.15% |
| Cost-sensitive (c=1) | NO_MATCH | 17 | 0 | 1 | 16 | 0.00% | — | 100.00% |
| Cost-sensitive (c=2) · primary | SYNONYM | 78 | 14 | 12 | 52 | 53.85% | 17.95% | 46.15% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 51 | 21 | 2 | 28 | 91.30% | 41.18% | 8.70% |
| Cost-sensitive (c=2) · primary | TYPO | 1072 | 346 | 46 | 680 | 88.27% | 32.28% | 11.73% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 78 | 10 | 3 | 65 | 76.92% | 12.82% | 23.08% |
| Cost-sensitive (c=4) | PARAPHRASE | 51 | 12 | 1 | 38 | 92.31% | 23.53% | 7.69% |
| Cost-sensitive (c=4) | TYPO | 1072 | 191 | 11 | 870 | 94.55% | 17.82% | 5.45% |
| Cost-sensitive (c=4) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 78 | 2 | 0 | 76 | 100.00% | 2.56% | 0.00% |
| Cost-sensitive (c=9) | PARAPHRASE | 51 | 0 | 0 | 51 | — | 0.00% | — |
| Cost-sensitive (c=9) | TYPO | 1072 | 11 | 0 | 1061 | 100.00% | 1.03% | 0.00% |
| Cost-sensitive (c=9) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |

## Two ways to order the same expressions

Illustration only, not benchmark measurements. A: order benchmark expressions by top-1 similarity, largest first. B: order the same expressions by the top-1 minus top-2 margin, largest first. Similarity puts Expression 1 first; margin puts Expression 2 first. Each expression keeps its original top-1 URI.

| Expression | Top-1 | Top-2 | Margin | Order A: similarity | Order B: margin |
|---|---:|---:|---:|---|---|
| Expression 1 | 0.95 | 0.94 | 0.01 | 1st | 2nd |
| Expression 2 | 0.91 | 0.75 | 0.16 | 2nd | 1st |

## Test: comparing the two orderings

For each ordering, accept more expressions step by step and measure the fraction of accepted mappings that are wrong. AURC summarizes the risk across that sequence: a smaller value is better. Compare the two values within a row. Cases A / B shows the available expression counts for similarity / margin.

![Test AURC comparison: lower is better](aurc-comparison-test.png)

| Group | Cases A / B | A: similarity AURC ↓ | B: margin AURC ↓ | Lower observed AURC |
|---|---|---:|---:|---|
| SYNONYM | 78 / 78 | 0.4581 | 0.5356 | Top-1 similarity |
| PARAPHRASE | 51 / 51 | 0.1991 | 0.2895 | Top-1 similarity |
| TYPO | 1,072 / 1,072 | 0.1501 | 0.1092 | Top-1 − top-2 margin |
| All non-EXACT combined | 1,218 / 1,218 | 0.1730 | 0.1412 | Top-1 − top-2 margin |

## Development: comparing the two orderings

For each ordering, accept more expressions step by step and measure the fraction of accepted mappings that are wrong. AURC summarizes the risk across that sequence: a smaller value is better. Compare the two values within a row. Cases A / B shows the available expression counts for similarity / margin.

![Development AURC comparison: lower is better](aurc-comparison-development.png)

| Group | Cases A / B | A: similarity AURC ↓ | B: margin AURC ↓ | Lower observed AURC |
|---|---|---:|---:|---|
| SYNONYM | 165 / 165 | 0.5480 | 0.5395 | Top-1 − top-2 margin |
| PARAPHRASE | 100 / 100 | 0.1813 | 0.1648 | Top-1 − top-2 margin |
| TYPO | 2,504 / 2,504 | 0.1433 | 0.0948 | Top-1 − top-2 margin |
| All non-EXACT combined | 2,808 / 2,808 | 0.1688 | 0.1192 | Top-1 − top-2 margin |
