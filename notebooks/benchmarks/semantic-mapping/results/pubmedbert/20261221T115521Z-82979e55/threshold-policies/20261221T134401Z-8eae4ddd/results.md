# Threshold policy analysis

Configuration: `pubmedbert`

Policies were selected on development only. Evaluation is retrospective and exploratory.

Parameters: `{'primary_cost': 2.0, 'costs': [0.0, 1.0, 2.0, 4.0, 9.0], 'precision_target': 0.95, 'max_no_match_false_acceptance': 0.05, 'min_accepted_per_mapping_group': 20}`

## Development

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 10.01% | 96.09% | 3.91% | 0.00% |
| Legacy (c=0) | selected | 0.5439532261187671 | 84.26% | 71.94% | 28.06% | 12.82% |
| Cost-sensitive (c=1) | selected | 0.677921056822037 | 56.77% | 81.18% | 18.82% | 2.56% |
| Cost-sensitive (c=2) · primary | selected | 0.7571940439769886 | 38.18% | 87.13% | 12.87% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.9580343519036613 | 2.67% | 98.67% | 1.33% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.9580343519036613 | 2.67% | 98.67% | 1.33% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 165 | 9 | 7 | 149 | 56.25% | 5.45% | 43.75% |
| Fixed reference | PARAPHRASE | 100 | 1 | 0 | 99 | 100.00% | 1.00% | 0.00% |
| Fixed reference | TYPO | 2504 | 260 | 4 | 2240 | 98.48% | 10.38% | 1.52% |
| Fixed reference | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Legacy (c=0) | SYNONYM | 165 | 59 | 88 | 18 | 40.14% | 35.76% | 59.86% |
| Legacy (c=0) | PARAPHRASE | 100 | 51 | 33 | 16 | 60.71% | 51.00% | 39.29% |
| Legacy (c=0) | TYPO | 2504 | 1592 | 538 | 374 | 74.74% | 63.58% | 25.26% |
| Legacy (c=0) | NO_MATCH | 39 | 0 | 5 | 34 | 0.00% | — | 100.00% |
| Cost-sensitive (c=1) | SYNONYM | 165 | 46 | 55 | 64 | 45.54% | 27.88% | 54.46% |
| Cost-sensitive (c=1) | PARAPHRASE | 100 | 37 | 7 | 56 | 84.09% | 37.00% | 15.91% |
| Cost-sensitive (c=1) | TYPO | 2504 | 1211 | 237 | 1056 | 83.63% | 48.36% | 16.37% |
| Cost-sensitive (c=1) | NO_MATCH | 39 | 0 | 1 | 38 | 0.00% | — | 100.00% |
| Cost-sensitive (c=2) · primary | SYNONYM | 165 | 33 | 32 | 100 | 50.77% | 20.00% | 49.23% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 100 | 22 | 1 | 77 | 95.65% | 22.00% | 4.35% |
| Cost-sensitive (c=2) · primary | TYPO | 2504 | 879 | 105 | 1520 | 89.33% | 35.10% | 10.67% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 165 | 1 | 0 | 164 | 100.00% | 0.61% | 0.00% |
| Cost-sensitive (c=4) | PARAPHRASE | 100 | 0 | 0 | 100 | — | 0.00% | — |
| Cost-sensitive (c=4) | TYPO | 2504 | 73 | 1 | 2430 | 98.65% | 2.92% | 1.35% |
| Cost-sensitive (c=4) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 165 | 1 | 0 | 164 | 100.00% | 0.61% | 0.00% |
| Cost-sensitive (c=9) | PARAPHRASE | 100 | 0 | 0 | 100 | — | 0.00% | — |
| Cost-sensitive (c=9) | TYPO | 2504 | 73 | 1 | 2430 | 98.65% | 2.92% | 1.35% |
| Cost-sensitive (c=9) | NO_MATCH | 39 | 0 | 0 | 39 | — | — | — |
## Test

| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |
|---|---|---:|---:|---:|---:|---:|
| Fixed reference | selected | 0.9 | 8.54% | 97.12% | 2.88% | 0.00% |
| Legacy (c=0) | selected | 0.5439532261187671 | 83.74% | 70.88% | 29.12% | 23.53% |
| Cost-sensitive (c=1) | selected | 0.677921056822037 | 56.40% | 78.89% | 21.11% | 5.88% |
| Cost-sensitive (c=2) · primary | selected | 0.7571940439769886 | 37.52% | 87.53% | 12.47% | 0.00% |
| Cost-sensitive (c=4) | selected | 0.9580343519036613 | 1.81% | 100.00% | 0.00% | 0.00% |
| Cost-sensitive (c=9) | selected | 0.9580343519036613 | 1.81% | 100.00% | 0.00% | 0.00% |
| Empirical constraints | infeasible | — | — | — | — | — |

| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed reference | SYNONYM | 78 | 6 | 1 | 71 | 85.71% | 7.69% | 14.29% |
| Fixed reference | PARAPHRASE | 51 | 1 | 0 | 50 | 100.00% | 1.96% | 0.00% |
| Fixed reference | TYPO | 1072 | 94 | 2 | 976 | 97.92% | 8.77% | 2.08% |
| Fixed reference | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Legacy (c=0) | SYNONYM | 78 | 31 | 35 | 12 | 46.97% | 39.74% | 53.03% |
| Legacy (c=0) | PARAPHRASE | 51 | 28 | 15 | 8 | 65.12% | 54.90% | 34.88% |
| Legacy (c=0) | TYPO | 1072 | 664 | 243 | 165 | 73.21% | 61.94% | 26.79% |
| Legacy (c=0) | NO_MATCH | 17 | 0 | 4 | 13 | 0.00% | — | 100.00% |
| Cost-sensitive (c=1) | SYNONYM | 78 | 25 | 21 | 32 | 54.35% | 32.05% | 45.65% |
| Cost-sensitive (c=1) | PARAPHRASE | 51 | 16 | 2 | 33 | 88.89% | 31.37% | 11.11% |
| Cost-sensitive (c=1) | TYPO | 1072 | 501 | 121 | 450 | 80.55% | 46.74% | 19.45% |
| Cost-sensitive (c=1) | NO_MATCH | 17 | 0 | 1 | 16 | 0.00% | — | 100.00% |
| Cost-sensitive (c=2) · primary | SYNONYM | 78 | 19 | 11 | 48 | 63.33% | 24.36% | 36.67% |
| Cost-sensitive (c=2) · primary | PARAPHRASE | 51 | 14 | 0 | 37 | 100.00% | 27.45% | 0.00% |
| Cost-sensitive (c=2) · primary | TYPO | 1072 | 367 | 46 | 659 | 88.86% | 34.24% | 11.14% |
| Cost-sensitive (c=2) · primary | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=4) | SYNONYM | 78 | 1 | 0 | 77 | 100.00% | 1.28% | 0.00% |
| Cost-sensitive (c=4) | PARAPHRASE | 51 | 0 | 0 | 51 | — | 0.00% | — |
| Cost-sensitive (c=4) | TYPO | 1072 | 21 | 0 | 1051 | 100.00% | 1.96% | 0.00% |
| Cost-sensitive (c=4) | NO_MATCH | 17 | 0 | 0 | 17 | — | — | — |
| Cost-sensitive (c=9) | SYNONYM | 78 | 1 | 0 | 77 | 100.00% | 1.28% | 0.00% |
| Cost-sensitive (c=9) | PARAPHRASE | 51 | 0 | 0 | 51 | — | 0.00% | — |
| Cost-sensitive (c=9) | TYPO | 1072 | 21 | 0 | 1051 | 100.00% | 1.96% | 0.00% |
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
| SYNONYM | 78 / 78 | 0.3857 | 0.4407 | Top-1 similarity |
| PARAPHRASE | 51 / 51 | 0.1938 | 0.2774 | Top-1 similarity |
| TYPO | 1,072 / 1,072 | 0.1606 | 0.1356 | Top-1 − top-2 margin |
| All non-EXACT combined | 1,218 / 1,218 | 0.1804 | 0.1619 | Top-1 − top-2 margin |

## Development: comparing the two orderings

For each ordering, accept more expressions step by step and measure the fraction of accepted mappings that are wrong. AURC summarizes the risk across that sequence: a smaller value is better. Compare the two values within a row. Cases A / B shows the available expression counts for similarity / margin.

![Development AURC comparison: lower is better](aurc-comparison-development.png)

| Group | Cases A / B | A: similarity AURC ↓ | B: margin AURC ↓ | Lower observed AURC |
|---|---|---:|---:|---|
| SYNONYM | 165 / 165 | 0.5321 | 0.4630 | Top-1 − top-2 margin |
| PARAPHRASE | 100 / 100 | 0.2219 | 0.2343 | Top-1 similarity |
| TYPO | 2,504 / 2,504 | 0.1436 | 0.1265 | Top-1 − top-2 margin |
| All non-EXACT combined | 2,808 / 2,808 | 0.1717 | 0.1501 | Top-1 − top-2 margin |
