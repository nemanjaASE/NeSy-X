# Threshold policy analysis

Configuration: `sapbert-xlmr-cls`

Policies were selected on development only. Evaluation is retrospective and exploratory.

Parameters: `{'primary_cost': 2.0, 'costs': [0.0, 1.0, 2.0, 4.0, 9.0], 'precision_target': 0.95, 'max_no_match_false_acceptance': 0.05, 'min_accepted_per_mapping_group': 20}`

## Development

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 32.94% | 98.49% | 1.51% | 0.00% |
| Legacy (c=0) | selected | 0.5861082462544293 | 92.56% | 86.84% | 13.16% | 5.13% |
| Cost-sensitive (c=1) | selected | 0.7083772225643299 | 74.93% | 92.44% | 7.56% | 0.00% |
| Cost-sensitive (c=2) · primary | selected | 0.7083772225643299 | 74.93% | 92.44% | 7.56% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.80112229076293 | 55.84% | 96.24% | 3.76% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.8666945749267289 | 41.27% | 98.27% | 1.73% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 165 | 32 | 9 | 124 | 78.05% | 19.39% | 21.95% |
| Fixed reference | PARAPHRASE | 100 | 6 | 0 | 94 | 100.00% | 6.00% | 0.00% |
| Fixed reference | TYPO | 2504 | 873 | 5 | 1626 | 99.43% | 34.86% | 0.57% |
| Fixed reference | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Legacy (c=0) | SYNONYM | 165 | 85 | 69 | 11 | 55.19% | 51.52% | 44.81% |
| Legacy (c=0) | PARAPHRASE | 100 | 73 | 23 | 4 | 76.04% | 73.00% | 23.96% |
| Legacy (c=0) | TYPO | 2504 | 2099 | 248 | 157 | 89.43% | 83.83% | 10.57% |
| Legacy (c=0) | NO_MATCH | 39 | 0 | 2 | 37 | 0.00% | — | 100.00% |
| Cost-sensitive (c=1) | SYNONYM | 165 | 77 | 40 | 48 | 65.81% | 46.67% | 34.19% |
| Cost-sensitive (c=1) | PARAPHRASE | 100 | 63 | 12 | 25 | 84.00% | 63.00% | 16.00% |
| Cost-sensitive (c=1) | TYPO | 2504 | 1805 | 107 | 592 | 94.40% | 72.08% | 5.60% |
| Cost-sensitive (c=1) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=2) · primary | SYNONYM | 165 | 77 | 40 | 48 | 65.81% | 46.67% | 34.19% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 100 | 63 | 12 | 25 | 84.00% | 63.00% | 16.00% |
| Cost-sensitive (c=2) · primary | TYPO | 2504 | 1805 | 107 | 592 | 94.40% | 72.08% | 5.60% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 165 | 55 | 22 | 88 | 71.43% | 33.33% | 28.57% |
| Cost-sensitive (c=4) | PARAPHRASE | 100 | 43 | 2 | 55 | 95.56% | 43.00% | 4.44% |
| Cost-sensitive (c=4) | TYPO | 2504 | 1411 | 35 | 1058 | 97.58% | 56.35% | 2.42% |
| Cost-sensitive (c=4) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 165 | 38 | 10 | 117 | 79.17% | 23.03% | 20.83% |
| Cost-sensitive (c=9) | PARAPHRASE | 100 | 20 | 0 | 80 | 100.00% | 20.00% | 0.00% |
| Cost-sensitive (c=9) | TYPO | 2504 | 1081 | 10 | 1413 | 99.08% | 43.17% | 0.92% |
| Cost-sensitive (c=9) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
## Test

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 32.10% | 99.23% | 0.77% | 0.00% |
| Legacy (c=0) | selected | 0.5861082462544293 | 92.94% | 85.78% | 14.22% | 11.76% |
| Cost-sensitive (c=1) | selected | 0.7083772225643299 | 76.44% | 90.23% | 9.77% | 0.00% |
| Cost-sensitive (c=2) · primary | selected | 0.7083772225643299 | 76.44% | 90.23% | 9.77% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.80112229076293 | 54.68% | 95.65% | 4.35% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.8666945749267289 | 40.89% | 97.99% | 2.01% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 78 | 15 | 2 | 61 | 88.24% | 19.23% | 11.76% |
| Fixed reference | PARAPHRASE | 51 | 6 | 0 | 45 | 100.00% | 11.76% | 0.00% |
| Fixed reference | TYPO | 1072 | 367 | 1 | 704 | 99.73% | 34.24% | 0.27% |
| Fixed reference | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Legacy (c=0) | SYNONYM | 78 | 33 | 41 | 4 | 44.59% | 42.31% | 55.41% |
| Legacy (c=0) | PARAPHRASE | 51 | 40 | 10 | 1 | 80.00% | 78.43% | 20.00% |
| Legacy (c=0) | TYPO | 1072 | 898 | 108 | 66 | 89.26% | 83.77% | 10.74% |
| Legacy (c=0) | NO_MATCH | 17 | 0 | 2 | 15 | 0.00% | — | 100.00% |
| Cost-sensitive (c=1) | SYNONYM | 78 | 31 | 32 | 15 | 49.21% | 39.74% | 50.79% |
| Cost-sensitive (c=1) | PARAPHRASE | 51 | 33 | 5 | 13 | 86.84% | 64.71% | 13.16% |
| Cost-sensitive (c=1) | TYPO | 1072 | 776 | 54 | 242 | 93.49% | 72.39% | 6.51% |
| Cost-sensitive (c=1) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=2) · primary | SYNONYM | 78 | 31 | 32 | 15 | 49.21% | 39.74% | 50.79% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 51 | 33 | 5 | 13 | 86.84% | 64.71% | 13.16% |
| Cost-sensitive (c=2) · primary | TYPO | 1072 | 776 | 54 | 242 | 93.49% | 72.39% | 6.51% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 78 | 22 | 13 | 43 | 62.86% | 28.21% | 37.14% |
| Cost-sensitive (c=4) | PARAPHRASE | 51 | 27 | 0 | 24 | 100.00% | 52.94% | 0.00% |
| Cost-sensitive (c=4) | TYPO | 1072 | 588 | 16 | 468 | 97.35% | 54.85% | 2.65% |
| Cost-sensitive (c=4) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 78 | 18 | 4 | 56 | 81.82% | 23.08% | 18.18% |
| Cost-sensitive (c=9) | PARAPHRASE | 51 | 16 | 0 | 35 | 100.00% | 31.37% | 0.00% |
| Cost-sensitive (c=9) | TYPO | 1072 | 454 | 6 | 612 | 98.70% | 42.35% | 1.30% |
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
| SYNONYM | 78 / 78 | 0.3476 | 0.2884 | Top-1 − top-2 margin |
| PARAPHRASE | 51 / 51 | 0.0538 | 0.0617 | Top-1 similarity |
| TYPO | 1,072 / 1,072 | 0.0351 | 0.0262 | Top-1 − top-2 margin |
| All non-EXACT combined | 1,218 / 1,218 | 0.0540 | 0.0400 | Top-1 − top-2 margin |

## Development: comparing the two orderings

For each ordering, accept more expressions step by step and measure the fraction of accepted mappings that are wrong. AURC summarizes the risk across that sequence: a smaller value is better. Compare the two values within a row. Cases A / B shows the available expression counts for similarity / margin.

![Development AURC comparison: lower is better](aurc-comparison-development.png)

| Group | Cases A / B | A: similarity AURC ↓ | B: margin AURC ↓ | Lower observed AURC |
|---|---|---:|---:|---|
| SYNONYM | 165 / 165 | 0.2984 | 0.3026 | Top-1 similarity |
| PARAPHRASE | 100 / 100 | 0.1009 | 0.1092 | Top-1 similarity |
| TYPO | 2,504 / 2,504 | 0.0315 | 0.0217 | Top-1 − top-2 margin |
| All non-EXACT combined | 2,808 / 2,808 | 0.0477 | 0.0370 | Top-1 − top-2 margin |
