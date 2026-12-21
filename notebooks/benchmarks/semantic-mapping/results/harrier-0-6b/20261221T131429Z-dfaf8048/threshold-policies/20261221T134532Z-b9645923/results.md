# Threshold policy analysis

Configuration: `harrier-0-6b`

Policies were selected on development only. Evaluation is retrospective and exploratory.

Parameters: `{'primary_cost': 2.0, 'costs': [0.0, 1.0, 2.0, 4.0, 9.0], 'precision_target': 0.95, 'max_no_match_false_acceptance': 0.05, 'min_accepted_per_mapping_group': 20}`

## Development

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 1.32% | 100.00% | 0.00% | 0.00% |
| Legacy (c=0) | selected | 0.7948702467182283 | 82.37% | 81.02% | 18.98% | 0.00% |
| Cost-sensitive (c=1) | selected | 0.8310421786743362 | 59.79% | 88.03% | 11.97% | 0.00% |
| Cost-sensitive (c=2) · primary | selected | 0.8433538677296014 | 49.64% | 91.46% | 8.54% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.8577022964111127 | 35.47% | 94.68% | 5.32% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.871811170918613 | 20.83% | 96.75% | 3.25% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 165 | 0 | 0 | 165 | — | 0.00% | — |
| Fixed reference | PARAPHRASE | 100 | 0 | 0 | 100 | — | 0.00% | — |
| Fixed reference | TYPO | 2504 | 37 | 0 | 2467 | 100.00% | 1.48% | 0.00% |
| Fixed reference | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Legacy (c=0) | SYNONYM | 165 | 53 | 84 | 28 | 38.69% | 32.12% | 61.31% |
| Legacy (c=0) | PARAPHRASE | 100 | 59 | 32 | 9 | 64.84% | 59.00% | 35.16% |
| Legacy (c=0) | TYPO | 2504 | 1762 | 323 | 419 | 84.51% | 70.37% | 15.49% |
| Legacy (c=0) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=1) | SYNONYM | 165 | 37 | 33 | 95 | 52.86% | 22.42% | 47.14% |
| Cost-sensitive (c=1) | PARAPHRASE | 100 | 45 | 14 | 41 | 76.27% | 45.00% | 23.73% |
| Cost-sensitive (c=1) | TYPO | 2504 | 1396 | 154 | 954 | 90.06% | 55.75% | 9.94% |
| Cost-sensitive (c=1) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=2) · primary | SYNONYM | 165 | 24 | 20 | 121 | 54.55% | 14.55% | 45.45% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 100 | 38 | 5 | 57 | 88.37% | 38.00% | 11.63% |
| Cost-sensitive (c=2) · primary | TYPO | 2504 | 1213 | 94 | 1197 | 92.81% | 48.44% | 7.19% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 165 | 15 | 8 | 142 | 65.22% | 9.09% | 34.78% |
| Cost-sensitive (c=4) | PARAPHRASE | 100 | 20 | 1 | 79 | 95.24% | 20.00% | 4.76% |
| Cost-sensitive (c=4) | TYPO | 2504 | 908 | 44 | 1552 | 95.38% | 36.26% | 4.62% |
| Cost-sensitive (c=4) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 165 | 5 | 2 | 158 | 71.43% | 3.03% | 28.57% |
| Cost-sensitive (c=9) | PARAPHRASE | 100 | 8 | 0 | 92 | 100.00% | 8.00% | 0.00% |
| Cost-sensitive (c=9) | TYPO | 2504 | 553 | 17 | 1934 | 97.02% | 22.08% | 2.98% |
| Cost-sensitive (c=9) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
## Test

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 1.72% | 100.00% | 0.00% | 0.00% |
| Legacy (c=0) | selected | 0.7948702467182283 | 83.42% | 81.10% | 18.90% | 0.00% |
| Cost-sensitive (c=1) | selected | 0.8310421786743362 | 61.41% | 87.70% | 12.30% | 0.00% |
| Cost-sensitive (c=2) · primary | selected | 0.8433538677296014 | 52.30% | 90.27% | 9.73% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.8577022964111127 | 36.29% | 94.34% | 5.66% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.871811170918613 | 20.85% | 97.64% | 2.36% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 78 | 0 | 0 | 78 | — | 0.00% | — |
| Fixed reference | PARAPHRASE | 51 | 0 | 0 | 51 | — | 0.00% | — |
| Fixed reference | TYPO | 1072 | 21 | 0 | 1051 | 100.00% | 1.96% | 0.00% |
| Fixed reference | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Legacy (c=0) | SYNONYM | 78 | 24 | 39 | 15 | 38.10% | 30.77% | 61.90% |
| Legacy (c=0) | PARAPHRASE | 51 | 36 | 11 | 4 | 76.60% | 70.59% | 23.40% |
| Legacy (c=0) | TYPO | 1072 | 764 | 142 | 166 | 84.33% | 71.27% | 15.67% |
| Legacy (c=0) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=1) | SYNONYM | 78 | 15 | 16 | 47 | 48.39% | 19.23% | 51.61% |
| Cost-sensitive (c=1) | PARAPHRASE | 51 | 24 | 7 | 20 | 77.42% | 47.06% | 22.58% |
| Cost-sensitive (c=1) | TYPO | 1072 | 617 | 69 | 386 | 89.94% | 57.56% | 10.06% |
| Cost-sensitive (c=1) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=2) · primary | SYNONYM | 78 | 13 | 11 | 54 | 54.17% | 16.67% | 45.83% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 51 | 18 | 4 | 29 | 81.82% | 35.29% | 18.18% |
| Cost-sensitive (c=2) · primary | TYPO | 1072 | 544 | 47 | 481 | 92.05% | 50.75% | 7.95% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 78 | 10 | 2 | 66 | 83.33% | 12.82% | 16.67% |
| Cost-sensitive (c=4) | PARAPHRASE | 51 | 8 | 2 | 41 | 80.00% | 15.69% | 20.00% |
| Cost-sensitive (c=4) | TYPO | 1072 | 399 | 21 | 652 | 95.00% | 37.22% | 5.00% |
| Cost-sensitive (c=4) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 78 | 2 | 1 | 75 | 66.67% | 2.56% | 33.33% |
| Cost-sensitive (c=9) | PARAPHRASE | 51 | 4 | 0 | 47 | 100.00% | 7.84% | 0.00% |
| Cost-sensitive (c=9) | TYPO | 1072 | 242 | 5 | 825 | 97.98% | 22.57% | 2.02% |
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
| SYNONYM | 78 / 78 | 0.5013 | 0.5891 | Top-1 similarity |
| PARAPHRASE | 51 / 51 | 0.1936 | 0.1831 | Top-1 − top-2 margin |
| TYPO | 1,072 / 1,072 | 0.0808 | 0.0680 | Top-1 − top-2 margin |
| All non-EXACT combined | 1,218 / 1,218 | 0.1025 | 0.0952 | Top-1 − top-2 margin |

## Development: comparing the two orderings

For each ordering, accept more expressions step by step and measure the fraction of accepted mappings that are wrong. AURC summarizes the risk across that sequence: a smaller value is better. Compare the two values within a row. Cases A / B shows the available expression counts for similarity / margin.

![Development AURC comparison: lower is better](aurc-comparison-development.png)

| Group | Cases A / B | A: similarity AURC ↓ | B: margin AURC ↓ | Lower observed AURC |
|---|---|---:|---:|---|
| SYNONYM | 165 / 165 | 0.5132 | 0.4766 | Top-1 − top-2 margin |
| PARAPHRASE | 100 / 100 | 0.1908 | 0.1817 | Top-1 − top-2 margin |
| TYPO | 2,504 / 2,504 | 0.0838 | 0.0651 | Top-1 − top-2 margin |
| All non-EXACT combined | 2,808 / 2,808 | 0.1047 | 0.0886 | Top-1 − top-2 margin |
