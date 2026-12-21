# Threshold policy analysis

Configuration: `e5-large-query`

Policies were selected on development only. Evaluation is retrospective and exploratory.

Parameters: `{'primary_cost': 2.0, 'costs': [0.0, 1.0, 2.0, 4.0, 9.0], 'precision_target': 0.95, 'max_no_match_false_acceptance': 0.05, 'min_accepted_per_mapping_group': 20}`

## Development

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 85.79% | 93.77% | 6.23% | 2.56% |
| Legacy (c=0) | selected | 0.8913536324460465 | 90.46% | 93.03% | 6.97% | 5.13% |
| Cost-sensitive (c=1) | selected | 0.9255760923501644 | 68.52% | 96.62% | 3.38% | 0.00% |
| Cost-sensitive (c=2) · primary | selected | 0.9277448758437576 | 66.77% | 96.91% | 3.09% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.9557963342369884 | 42.77% | 98.83% | 1.17% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.9647741103360237 | 35.08% | 99.19% | 0.81% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 165 | 56 | 73 | 36 | 43.41% | 33.94% | 56.59% |
| Fixed reference | PARAPHRASE | 100 | 61 | 19 | 20 | 76.25% | 61.00% | 23.75% |
| Fixed reference | TYPO | 2504 | 2142 | 57 | 305 | 97.41% | 85.54% | 2.59% |
| Fixed reference | NO_MATCH | 39 | 0 | 1 | 38 | 0.00% | — | 100.00% |
| Legacy (c=0) | SYNONYM | 165 | 56 | 83 | 26 | 40.29% | 33.94% | 59.71% |
| Legacy (c=0) | PARAPHRASE | 100 | 64 | 24 | 12 | 72.73% | 64.00% | 27.27% |
| Legacy (c=0) | TYPO | 2504 | 2243 | 68 | 193 | 97.06% | 89.58% | 2.94% |
| Legacy (c=0) | NO_MATCH | 39 | 0 | 2 | 37 | 0.00% | — | 100.00% |
| Cost-sensitive (c=1) | SYNONYM | 165 | 50 | 39 | 76 | 56.18% | 30.30% | 43.82% |
| Cost-sensitive (c=1) | PARAPHRASE | 100 | 46 | 5 | 49 | 90.20% | 46.00% | 9.80% |
| Cost-sensitive (c=1) | TYPO | 2504 | 1763 | 21 | 720 | 98.82% | 70.41% | 1.18% |
| Cost-sensitive (c=1) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=2) · primary | SYNONYM | 165 | 48 | 35 | 82 | 57.83% | 29.09% | 42.17% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 100 | 44 | 5 | 51 | 89.80% | 44.00% | 10.20% |
| Cost-sensitive (c=2) · primary | TYPO | 2504 | 1725 | 18 | 761 | 98.97% | 68.89% | 1.03% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 165 | 26 | 9 | 130 | 74.29% | 15.76% | 25.71% |
| Cost-sensitive (c=4) | PARAPHRASE | 100 | 14 | 0 | 86 | 100.00% | 14.00% | 0.00% |
| Cost-sensitive (c=4) | TYPO | 2504 | 1147 | 5 | 1352 | 99.57% | 45.81% | 0.43% |
| Cost-sensitive (c=4) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 165 | 20 | 4 | 141 | 83.33% | 12.12% | 16.67% |
| Cost-sensitive (c=9) | PARAPHRASE | 100 | 6 | 0 | 94 | 100.00% | 6.00% | 0.00% |
| Cost-sensitive (c=9) | TYPO | 2504 | 951 | 4 | 1549 | 99.58% | 37.98% | 0.42% |
| Cost-sensitive (c=9) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
## Test

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 86.70% | 93.28% | 6.72% | 5.88% |
| Legacy (c=0) | selected | 0.8913536324460465 | 91.38% | 92.72% | 7.28% | 5.88% |
| Cost-sensitive (c=1) | selected | 0.9255760923501644 | 68.88% | 96.31% | 3.69% | 0.00% |
| Cost-sensitive (c=2) · primary | selected | 0.9277448758437576 | 67.41% | 96.83% | 3.17% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.9557963342369884 | 41.46% | 98.81% | 1.19% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.9647741103360237 | 33.09% | 98.76% | 1.24% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 78 | 27 | 37 | 14 | 42.19% | 34.62% | 57.81% |
| Fixed reference | PARAPHRASE | 51 | 29 | 15 | 7 | 65.91% | 56.86% | 34.09% |
| Fixed reference | TYPO | 1072 | 929 | 18 | 125 | 98.10% | 86.66% | 1.90% |
| Fixed reference | NO_MATCH | 17 | 0 | 1 | 16 | 0.00% | — | 100.00% |
| Legacy (c=0) | SYNONYM | 78 | 28 | 41 | 9 | 40.58% | 35.90% | 59.42% |
| Legacy (c=0) | PARAPHRASE | 51 | 30 | 15 | 6 | 66.67% | 58.82% | 33.33% |
| Legacy (c=0) | TYPO | 1072 | 974 | 24 | 74 | 97.60% | 90.86% | 2.40% |
| Legacy (c=0) | NO_MATCH | 17 | 0 | 1 | 16 | 0.00% | — | 100.00% |
| Cost-sensitive (c=1) | SYNONYM | 78 | 21 | 21 | 36 | 50.00% | 26.92% | 50.00% |
| Cost-sensitive (c=1) | PARAPHRASE | 51 | 24 | 4 | 23 | 85.71% | 47.06% | 14.29% |
| Cost-sensitive (c=1) | TYPO | 1072 | 763 | 6 | 303 | 99.22% | 71.18% | 0.78% |
| Cost-sensitive (c=1) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=2) · primary | SYNONYM | 78 | 21 | 17 | 40 | 55.26% | 26.92% | 44.74% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 51 | 23 | 3 | 25 | 88.46% | 45.10% | 11.54% |
| Cost-sensitive (c=2) · primary | TYPO | 1072 | 751 | 6 | 315 | 99.21% | 70.06% | 0.79% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 78 | 17 | 4 | 57 | 80.95% | 21.79% | 19.05% |
| Cost-sensitive (c=4) | PARAPHRASE | 51 | 7 | 0 | 44 | 100.00% | 13.73% | 0.00% |
| Cost-sensitive (c=4) | TYPO | 1072 | 475 | 2 | 595 | 99.58% | 44.31% | 0.42% |
| Cost-sensitive (c=4) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 78 | 14 | 3 | 61 | 82.35% | 17.95% | 17.65% |
| Cost-sensitive (c=9) | PARAPHRASE | 51 | 5 | 0 | 46 | 100.00% | 9.80% | 0.00% |
| Cost-sensitive (c=9) | TYPO | 1072 | 379 | 2 | 691 | 99.48% | 35.35% | 0.52% |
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
| SYNONYM | 78 / 78 | 0.3948 | 0.4353 | Top-1 similarity |
| PARAPHRASE | 51 / 51 | 0.1570 | 0.1900 | Top-1 similarity |
| TYPO | 1,072 / 1,072 | 0.0078 | 0.0022 | Top-1 − top-2 margin |
| All non-EXACT combined | 1,218 / 1,218 | 0.0286 | 0.0184 | Top-1 − top-2 margin |

## Development: comparing the two orderings

For each ordering, accept more expressions step by step and measure the fraction of accepted mappings that are wrong. AURC summarizes the risk across that sequence: a smaller value is better. Compare the two values within a row. Cases A / B shows the available expression counts for similarity / margin.

![Development AURC comparison: lower is better](aurc-comparison-development.png)

| Group | Cases A / B | A: similarity AURC ↓ | B: margin AURC ↓ | Lower observed AURC |
|---|---|---:|---:|---|
| SYNONYM | 165 / 165 | 0.4120 | 0.4092 | Top-1 − top-2 margin |
| PARAPHRASE | 100 / 100 | 0.1404 | 0.1578 | Top-1 similarity |
| TYPO | 2,504 / 2,504 | 0.0099 | 0.0034 | Top-1 − top-2 margin |
| All non-EXACT combined | 2,808 / 2,808 | 0.0280 | 0.0149 | Top-1 − top-2 margin |
