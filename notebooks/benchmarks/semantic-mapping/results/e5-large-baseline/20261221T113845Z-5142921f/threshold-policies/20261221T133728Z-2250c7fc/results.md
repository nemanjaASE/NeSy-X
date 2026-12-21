# Threshold policy analysis

Configuration: `e5-large-baseline`

Policies were selected on development only. Evaluation is retrospective and exploratory.

Parameters: `{'primary_cost': 2.0, 'costs': [0.0, 1.0, 2.0, 4.0, 9.0], 'precision_target': 0.95, 'max_no_match_false_acceptance': 0.05, 'min_accepted_per_mapping_group': 20}`

## Development

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 85.36% | 92.53% | 7.47% | 0.00% |
| Legacy (c=0) | selected | 0.8859037603837584 | 91.74% | 90.45% | 9.55% | 7.69% |
| Cost-sensitive (c=1) | selected | 0.9102160501583988 | 79.59% | 94.18% | 5.82% | 0.00% |
| Cost-sensitive (c=2) · primary | selected | 0.9350116819841807 | 59.33% | 97.42% | 2.58% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.9473338795683982 | 49.50% | 98.49% | 1.51% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.9642310128110376 | 31.87% | 99.11% | 0.89% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 165 | 50 | 84 | 31 | 37.31% | 30.30% | 62.69% |
| Fixed reference | PARAPHRASE | 100 | 40 | 18 | 42 | 68.97% | 40.00% | 31.03% |
| Fixed reference | TYPO | 2504 | 2128 | 77 | 299 | 96.51% | 84.98% | 3.49% |
| Fixed reference | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Legacy (c=0) | SYNONYM | 165 | 53 | 95 | 17 | 35.81% | 32.12% | 64.19% |
| Legacy (c=0) | PARAPHRASE | 100 | 51 | 33 | 16 | 60.71% | 51.00% | 39.29% |
| Legacy (c=0) | TYPO | 2504 | 2226 | 115 | 163 | 95.09% | 88.90% | 4.91% |
| Legacy (c=0) | NO_MATCH | 39 | 0 | 3 | 36 | 0.00% | — | 100.00% |
| Cost-sensitive (c=1) | SYNONYM | 165 | 50 | 69 | 46 | 42.02% | 30.30% | 57.98% |
| Cost-sensitive (c=1) | PARAPHRASE | 100 | 34 | 10 | 56 | 77.27% | 34.00% | 22.73% |
| Cost-sensitive (c=1) | TYPO | 2504 | 2021 | 51 | 432 | 97.54% | 80.71% | 2.46% |
| Cost-sensitive (c=1) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=2) · primary | SYNONYM | 165 | 44 | 24 | 97 | 64.71% | 26.67% | 35.29% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 100 | 9 | 1 | 90 | 90.00% | 9.00% | 10.00% |
| Cost-sensitive (c=2) · primary | TYPO | 2504 | 1570 | 18 | 916 | 98.87% | 62.70% | 1.13% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 165 | 33 | 13 | 119 | 71.74% | 20.00% | 28.26% |
| Cost-sensitive (c=4) | PARAPHRASE | 100 | 5 | 0 | 95 | 100.00% | 5.00% | 0.00% |
| Cost-sensitive (c=4) | TYPO | 2504 | 1331 | 8 | 1165 | 99.40% | 53.15% | 0.60% |
| Cost-sensitive (c=4) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 165 | 15 | 4 | 146 | 78.95% | 9.09% | 21.05% |
| Cost-sensitive (c=9) | PARAPHRASE | 100 | 1 | 0 | 99 | 100.00% | 1.00% | 0.00% |
| Cost-sensitive (c=9) | TYPO | 2504 | 871 | 4 | 1629 | 99.54% | 34.78% | 0.46% |
| Cost-sensitive (c=9) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
## Test

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 87.11% | 90.95% | 9.05% | 5.88% |
| Legacy (c=0) | selected | 0.8859037603837584 | 91.95% | 89.64% | 10.36% | 5.88% |
| Cost-sensitive (c=1) | selected | 0.9102160501583988 | 80.71% | 93.29% | 6.71% | 0.00% |
| Cost-sensitive (c=2) · primary | selected | 0.9350116819841807 | 61.66% | 96.54% | 3.46% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.9473338795683982 | 49.51% | 97.68% | 2.32% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.9642310128110376 | 29.15% | 98.59% | 1.41% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 78 | 23 | 48 | 7 | 32.39% | 29.49% | 67.61% |
| Fixed reference | PARAPHRASE | 51 | 21 | 13 | 17 | 61.76% | 41.18% | 38.24% |
| Fixed reference | TYPO | 1072 | 921 | 34 | 117 | 96.44% | 85.91% | 3.56% |
| Fixed reference | NO_MATCH | 17 | 0 | 1 | 16 | 0.00% | — | 100.00% |
| Legacy (c=0) | SYNONYM | 78 | 23 | 50 | 5 | 31.51% | 29.49% | 68.49% |
| Legacy (c=0) | PARAPHRASE | 51 | 25 | 19 | 7 | 56.82% | 49.02% | 43.18% |
| Legacy (c=0) | TYPO | 1072 | 956 | 46 | 70 | 95.41% | 89.18% | 4.59% |
| Legacy (c=0) | NO_MATCH | 17 | 0 | 1 | 16 | 0.00% | — | 100.00% |
| Cost-sensitive (c=1) | SYNONYM | 78 | 23 | 41 | 14 | 35.94% | 29.49% | 64.06% |
| Cost-sensitive (c=1) | PARAPHRASE | 51 | 16 | 3 | 32 | 84.21% | 31.37% | 15.79% |
| Cost-sensitive (c=1) | TYPO | 1072 | 878 | 22 | 172 | 97.56% | 81.90% | 2.44% |
| Cost-sensitive (c=1) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=2) · primary | SYNONYM | 78 | 18 | 14 | 46 | 56.25% | 23.08% | 43.75% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 51 | 4 | 0 | 47 | 100.00% | 7.84% | 0.00% |
| Cost-sensitive (c=2) · primary | TYPO | 1072 | 703 | 12 | 357 | 98.32% | 65.58% | 1.68% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 78 | 18 | 7 | 53 | 72.00% | 23.08% | 28.00% |
| Cost-sensitive (c=4) | PARAPHRASE | 51 | 2 | 0 | 49 | 100.00% | 3.92% | 0.00% |
| Cost-sensitive (c=4) | TYPO | 1072 | 569 | 7 | 496 | 98.78% | 53.08% | 1.22% |
| Cost-sensitive (c=4) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 78 | 9 | 3 | 66 | 75.00% | 11.54% | 25.00% |
| Cost-sensitive (c=9) | PARAPHRASE | 51 | 0 | 0 | 51 | — | 0.00% | — |
| Cost-sensitive (c=9) | TYPO | 1072 | 341 | 2 | 729 | 99.42% | 31.81% | 0.58% |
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
| SYNONYM | 78 / 78 | 0.4280 | 0.4670 | Top-1 similarity |
| PARAPHRASE | 51 / 51 | 0.2481 | 0.2761 | Top-1 similarity |
| TYPO | 1,072 / 1,072 | 0.0153 | 0.0066 | Top-1 − top-2 margin |
| All non-EXACT combined | 1,218 / 1,218 | 0.0377 | 0.0257 | Top-1 − top-2 margin |

## Development: comparing the two orderings

For each ordering, accept more expressions step by step and measure the fraction of accepted mappings that are wrong. AURC summarizes the risk across that sequence: a smaller value is better. Compare the two values within a row. Cases A / B shows the available expression counts for similarity / margin.

![Development AURC comparison: lower is better](aurc-comparison-development.png)

| Group | Cases A / B | A: similarity AURC ↓ | B: margin AURC ↓ | Lower observed AURC |
|---|---|---:|---:|---|
| SYNONYM | 165 / 165 | 0.4369 | 0.4254 | Top-1 − top-2 margin |
| PARAPHRASE | 100 / 100 | 0.2625 | 0.2221 | Top-1 − top-2 margin |
| TYPO | 2,504 / 2,504 | 0.0138 | 0.0077 | Top-1 − top-2 margin |
| All non-EXACT combined | 2,808 / 2,808 | 0.0333 | 0.0227 | Top-1 − top-2 margin |
