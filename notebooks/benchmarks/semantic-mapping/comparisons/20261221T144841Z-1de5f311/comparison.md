# Semantic mapping configuration comparison

Both threshold policies below use the same retrospective test partition. Thresholds are selected on development data only. All rates are percentages, followed by numerator/denominator. Undefined values are —.

**Recorded thresholds · Primary cost-sensitive (c=2)**

| Display name | Configuration ID | Fixed τ | Selected τ | Policy status |
|:---|---:|---:|---:|---:|
| E5 · raw | e5-large-baseline | 0.900000 | 0.935012 | Selected |
| E5 · query | e5-large-query | 0.900000 | 0.927745 | Selected |
| MiniLM | minilm | 0.900000 | 0.782172 | Selected |
| PubMedBERT | pubmedbert | 0.900000 | 0.757194 | Selected |
| SapBERT · XLM-R (CLS) | sapbert-xlmr-cls | 0.900000 | 0.708377 | Selected |
| Harrier · 0.6B | harrier-0-6b | 0.900000 | 0.843354 | Selected |

## Candidate retrieval — shared test partition

**Top-1 accuracy (%)**

| Configuration | SYNONYM · n=78 | PARAPHRASE · n=51 | TYPO · n=1,072 |
|:---|---:|---:|---:|
| E5 · raw | 29.49 (23/78) | 54.90 (28/51) | 93.19 (999/1072) |
| E5 · query | 37.18 (29/78) | 60.78 (31/51) | 97.01 (1040/1072) |
| MiniLM | 30.77 (24/78) | 52.94 (27/51) | 70.71 (758/1072) |
| PubMedBERT | 42.31 (33/78) | 58.82 (30/51) | 67.07 (719/1072) |
| SapBERT · XLM-R (CLS) | 44.87 (35/78) | 78.43 (40/51) | 85.91 (921/1072) |
| Harrier · 0.6B | 30.77 (24/78) | 72.55 (37/51) | 76.87 (824/1072) |

## Primary cost-sensitive (c=2) — shared test partition

**Accepted precision (%)**

| Configuration | SYNONYM · n=78 | PARAPHRASE · n=51 | TYPO · n=1,072 |
|:---|---:|---:|---:|
| E5 · raw | 56.25 (18/32) | 100.00 (4/4) | 98.32 (703/715) |
| E5 · query | 55.26 (21/38) | 88.46 (23/26) | 99.21 (751/757) |
| MiniLM | 53.85 (14/26) | 91.30 (21/23) | 88.27 (346/392) |
| PubMedBERT | 63.33 (19/30) | 100.00 (14/14) | 88.86 (367/413) |
| SapBERT · XLM-R (CLS) | 49.21 (31/63) | 86.84 (33/38) | 93.49 (776/830) |
| Harrier · 0.6B | 54.17 (13/24) | 81.82 (18/22) | 92.05 (544/591) |

**Correct mapping recall (%)**

| Configuration | SYNONYM · n=78 | PARAPHRASE · n=51 | TYPO · n=1,072 |
|:---|---:|---:|---:|
| E5 · raw | 23.08 (18/78) | 7.84 (4/51) | 65.58 (703/1072) |
| E5 · query | 26.92 (21/78) | 45.10 (23/51) | 70.06 (751/1072) |
| MiniLM | 17.95 (14/78) | 41.18 (21/51) | 32.28 (346/1072) |
| PubMedBERT | 24.36 (19/78) | 27.45 (14/51) | 34.24 (367/1072) |
| SapBERT · XLM-R (CLS) | 39.74 (31/78) | 64.71 (33/51) | 72.39 (776/1072) |
| Harrier · 0.6B | 16.67 (13/78) | 35.29 (18/51) | 50.75 (544/1072) |

**Coverage (%)**

| Configuration | SYNONYM · n=78 | PARAPHRASE · n=51 | TYPO · n=1,072 |
|:---|---:|---:|---:|
| E5 · raw | 41.03 (32/78) | 7.84 (4/51) | 66.70 (715/1072) |
| E5 · query | 48.72 (38/78) | 50.98 (26/51) | 70.62 (757/1072) |
| MiniLM | 33.33 (26/78) | 45.10 (23/51) | 36.57 (392/1072) |
| PubMedBERT | 38.46 (30/78) | 27.45 (14/51) | 38.53 (413/1072) |
| SapBERT · XLM-R (CLS) | 80.77 (63/78) | 74.51 (38/51) | 77.43 (830/1072) |
| Harrier · 0.6B | 30.77 (24/78) | 43.14 (22/51) | 55.13 (591/1072) |

**Selective risk (%)**

| Configuration | SYNONYM · n=78 | PARAPHRASE · n=51 | TYPO · n=1,072 |
|:---|---:|---:|---:|
| E5 · raw | 43.75 (14/32) | 0.00 (0/4) | 1.68 (12/715) |
| E5 · query | 44.74 (17/38) | 11.54 (3/26) | 0.79 (6/757) |
| MiniLM | 46.15 (12/26) | 8.70 (2/23) | 11.73 (46/392) |
| PubMedBERT | 36.67 (11/30) | 0.00 (0/14) | 11.14 (46/413) |
| SapBERT · XLM-R (CLS) | 50.79 (32/63) | 13.16 (5/38) | 6.51 (54/830) |
| Harrier · 0.6B | 45.83 (11/24) | 18.18 (4/22) | 7.95 (47/591) |

**NO_MATCH — rejection performance**

| Configuration | Cases | Rejected correctly | Accepted incorrectly | False acceptance (%) ↓ |
|:---|---:|---:|---:|---:|
| E5 · raw | 17 | 17 | 0 | 0.00 (0/17) |
| E5 · query | 17 | 17 | 0 | 0.00 (0/17) |
| MiniLM | 17 | 17 | 0 | 0.00 (0/17) |
| PubMedBERT | 17 | 17 | 0 | 0.00 (0/17) |
| SapBERT · XLM-R (CLS) | 17 | 17 | 0 | 0.00 (0/17) |
| Harrier · 0.6B | 17 | 17 | 0 | 0.00 (0/17) |

## Fixed thresholds — shared test partition

**Accepted precision (%)**

| Configuration | SYNONYM · n=78 | PARAPHRASE · n=51 | TYPO · n=1,072 |
|:---|---:|---:|---:|
| E5 · raw | 32.39 (23/71) | 61.76 (21/34) | 96.44 (921/955) |
| E5 · query | 42.19 (27/64) | 65.91 (29/44) | 98.10 (929/947) |
| MiniLM | 88.89 (8/9) | 100.00 (2/2) | 96.38 (133/138) |
| PubMedBERT | 85.71 (6/7) | 100.00 (1/1) | 97.92 (94/96) |
| SapBERT · XLM-R (CLS) | 88.24 (15/17) | 100.00 (6/6) | 99.73 (367/368) |
| Harrier · 0.6B | — (0/0) | — (0/0) | 100.00 (21/21) |

**Correct mapping recall (%)**

| Configuration | SYNONYM · n=78 | PARAPHRASE · n=51 | TYPO · n=1,072 |
|:---|---:|---:|---:|
| E5 · raw | 29.49 (23/78) | 41.18 (21/51) | 85.91 (921/1072) |
| E5 · query | 34.62 (27/78) | 56.86 (29/51) | 86.66 (929/1072) |
| MiniLM | 10.26 (8/78) | 3.92 (2/51) | 12.41 (133/1072) |
| PubMedBERT | 7.69 (6/78) | 1.96 (1/51) | 8.77 (94/1072) |
| SapBERT · XLM-R (CLS) | 19.23 (15/78) | 11.76 (6/51) | 34.24 (367/1072) |
| Harrier · 0.6B | 0.00 (0/78) | 0.00 (0/51) | 1.96 (21/1072) |

**Coverage (%)**

| Configuration | SYNONYM · n=78 | PARAPHRASE · n=51 | TYPO · n=1,072 |
|:---|---:|---:|---:|
| E5 · raw | 91.03 (71/78) | 66.67 (34/51) | 89.09 (955/1072) |
| E5 · query | 82.05 (64/78) | 86.27 (44/51) | 88.34 (947/1072) |
| MiniLM | 11.54 (9/78) | 3.92 (2/51) | 12.87 (138/1072) |
| PubMedBERT | 8.97 (7/78) | 1.96 (1/51) | 8.96 (96/1072) |
| SapBERT · XLM-R (CLS) | 21.79 (17/78) | 11.76 (6/51) | 34.33 (368/1072) |
| Harrier · 0.6B | 0.00 (0/78) | 0.00 (0/51) | 1.96 (21/1072) |

**Selective risk (%)**

| Configuration | SYNONYM · n=78 | PARAPHRASE · n=51 | TYPO · n=1,072 |
|:---|---:|---:|---:|
| E5 · raw | 67.61 (48/71) | 38.24 (13/34) | 3.56 (34/955) |
| E5 · query | 57.81 (37/64) | 34.09 (15/44) | 1.90 (18/947) |
| MiniLM | 11.11 (1/9) | 0.00 (0/2) | 3.62 (5/138) |
| PubMedBERT | 14.29 (1/7) | 0.00 (0/1) | 2.08 (2/96) |
| SapBERT · XLM-R (CLS) | 11.76 (2/17) | 0.00 (0/6) | 0.27 (1/368) |
| Harrier · 0.6B | — (0/0) | — (0/0) | 0.00 (0/21) |

**NO_MATCH — rejection performance**

| Configuration | Cases | Rejected correctly | Accepted incorrectly | False acceptance (%) ↓ |
|:---|---:|---:|---:|---:|
| E5 · raw | 17 | 16 | 1 | 5.88 (1/17) |
| E5 · query | 17 | 16 | 1 | 5.88 (1/17) |
| MiniLM | 17 | 17 | 0 | 0.00 (0/17) |
| PubMedBERT | 17 | 17 | 0 | 0.00 (0/17) |
| SapBERT · XLM-R (CLS) | 17 | 17 | 0 | 0.00 (0/17) |
| Harrier · 0.6B | 17 | 17 | 0 | 0.00 (0/17) |

## Decision outcomes

**Test decision counts · NO_MATCH AB is correct rejection**

| Configuration | Group | Policy | Cases | CA | WA | AB |
|:---|---:|---:|---:|---:|---:|---:|
| E5 · raw | SYNONYM | Fixed | 78 | 23 | 48 | 7 |
| E5 · raw | PARAPHRASE | Fixed | 51 | 21 | 13 | 17 |
| E5 · raw | TYPO | Fixed | 1072 | 921 | 34 | 117 |
| E5 · raw | NO_MATCH | Fixed | 17 | 0 | 1 | 16 |
| E5 · query | SYNONYM | Fixed | 78 | 27 | 37 | 14 |
| E5 · query | PARAPHRASE | Fixed | 51 | 29 | 15 | 7 |
| E5 · query | TYPO | Fixed | 1072 | 929 | 18 | 125 |
| E5 · query | NO_MATCH | Fixed | 17 | 0 | 1 | 16 |
| MiniLM | SYNONYM | Fixed | 78 | 8 | 1 | 69 |
| MiniLM | PARAPHRASE | Fixed | 51 | 2 | 0 | 49 |
| MiniLM | TYPO | Fixed | 1072 | 133 | 5 | 934 |
| MiniLM | NO_MATCH | Fixed | 17 | 0 | 0 | 17 |
| PubMedBERT | SYNONYM | Fixed | 78 | 6 | 1 | 71 |
| PubMedBERT | PARAPHRASE | Fixed | 51 | 1 | 0 | 50 |
| PubMedBERT | TYPO | Fixed | 1072 | 94 | 2 | 976 |
| PubMedBERT | NO_MATCH | Fixed | 17 | 0 | 0 | 17 |
| SapBERT · XLM-R (CLS) | SYNONYM | Fixed | 78 | 15 | 2 | 61 |
| SapBERT · XLM-R (CLS) | PARAPHRASE | Fixed | 51 | 6 | 0 | 45 |
| SapBERT · XLM-R (CLS) | TYPO | Fixed | 1072 | 367 | 1 | 704 |
| SapBERT · XLM-R (CLS) | NO_MATCH | Fixed | 17 | 0 | 0 | 17 |
| Harrier · 0.6B | SYNONYM | Fixed | 78 | 0 | 0 | 78 |
| Harrier · 0.6B | PARAPHRASE | Fixed | 51 | 0 | 0 | 51 |
| Harrier · 0.6B | TYPO | Fixed | 1072 | 21 | 0 | 1051 |
| Harrier · 0.6B | NO_MATCH | Fixed | 17 | 0 | 0 | 17 |
| E5 · raw | SYNONYM | Primary cost-sensitive (c=2) | 78 | 18 | 14 | 46 |
| E5 · raw | PARAPHRASE | Primary cost-sensitive (c=2) | 51 | 4 | 0 | 47 |
| E5 · raw | TYPO | Primary cost-sensitive (c=2) | 1072 | 703 | 12 | 357 |
| E5 · raw | NO_MATCH | Primary cost-sensitive (c=2) | 17 | 0 | 0 | 17 |
| E5 · query | SYNONYM | Primary cost-sensitive (c=2) | 78 | 21 | 17 | 40 |
| E5 · query | PARAPHRASE | Primary cost-sensitive (c=2) | 51 | 23 | 3 | 25 |
| E5 · query | TYPO | Primary cost-sensitive (c=2) | 1072 | 751 | 6 | 315 |
| E5 · query | NO_MATCH | Primary cost-sensitive (c=2) | 17 | 0 | 0 | 17 |
| MiniLM | SYNONYM | Primary cost-sensitive (c=2) | 78 | 14 | 12 | 52 |
| MiniLM | PARAPHRASE | Primary cost-sensitive (c=2) | 51 | 21 | 2 | 28 |
| MiniLM | TYPO | Primary cost-sensitive (c=2) | 1072 | 346 | 46 | 680 |
| MiniLM | NO_MATCH | Primary cost-sensitive (c=2) | 17 | 0 | 0 | 17 |
| PubMedBERT | SYNONYM | Primary cost-sensitive (c=2) | 78 | 19 | 11 | 48 |
| PubMedBERT | PARAPHRASE | Primary cost-sensitive (c=2) | 51 | 14 | 0 | 37 |
| PubMedBERT | TYPO | Primary cost-sensitive (c=2) | 1072 | 367 | 46 | 659 |
| PubMedBERT | NO_MATCH | Primary cost-sensitive (c=2) | 17 | 0 | 0 | 17 |
| SapBERT · XLM-R (CLS) | SYNONYM | Primary cost-sensitive (c=2) | 78 | 31 | 32 | 15 |
| SapBERT · XLM-R (CLS) | PARAPHRASE | Primary cost-sensitive (c=2) | 51 | 33 | 5 | 13 |
| SapBERT · XLM-R (CLS) | TYPO | Primary cost-sensitive (c=2) | 1072 | 776 | 54 | 242 |
| SapBERT · XLM-R (CLS) | NO_MATCH | Primary cost-sensitive (c=2) | 17 | 0 | 0 | 17 |
| Harrier · 0.6B | SYNONYM | Primary cost-sensitive (c=2) | 78 | 13 | 11 | 54 |
| Harrier · 0.6B | PARAPHRASE | Primary cost-sensitive (c=2) | 51 | 18 | 4 | 29 |
| Harrier · 0.6B | TYPO | Primary cost-sensitive (c=2) | 1072 | 544 | 47 | 481 |
| Harrier · 0.6B | NO_MATCH | Primary cost-sensitive (c=2) | 17 | 0 | 0 | 17 |

## Top-k retrieval and paired AURC

Common eligible test cases across configurations. AURC uses the same examples for both signals; it is not a single-threshold error percentage.

**SYNONYM · retained-candidate retrieval on common cases**

| Configuration | Recall@1 (%) | Recall@3 (%) | Recall@5 (%) |
|:---|---:|---:|---:|
| E5 · raw | 29.49 (23/78) | 39.74 (31/78) | 46.15 (36/78) |
| E5 · query | 37.18 (29/78) | 43.59 (34/78) | 48.72 (38/78) |
| MiniLM | 30.77 (24/78) | 39.74 (31/78) | 43.59 (34/78) |
| PubMedBERT | 42.31 (33/78) | 52.56 (41/78) | 58.97 (46/78) |
| SapBERT · XLM-R (CLS) | 44.87 (35/78) | 62.82 (49/78) | 73.08 (57/78) |
| Harrier · 0.6B | 30.77 (24/78) | 51.28 (40/78) | 65.38 (51/78) |

**PARAPHRASE · retained-candidate retrieval on common cases**

| Configuration | Recall@1 (%) | Recall@3 (%) | Recall@5 (%) |
|:---|---:|---:|---:|
| E5 · raw | 54.90 (28/51) | 78.43 (40/51) | 80.39 (41/51) |
| E5 · query | 60.78 (31/51) | 86.27 (44/51) | 90.20 (46/51) |
| MiniLM | 52.94 (27/51) | 74.51 (38/51) | 78.43 (40/51) |
| PubMedBERT | 58.82 (30/51) | 74.51 (38/51) | 78.43 (40/51) |
| SapBERT · XLM-R (CLS) | 78.43 (40/51) | 90.20 (46/51) | 90.20 (46/51) |
| Harrier · 0.6B | 72.55 (37/51) | 86.27 (44/51) | 92.16 (47/51) |

**TYPO · retained-candidate retrieval on common cases**

| Configuration | Recall@1 (%) | Recall@3 (%) | Recall@5 (%) |
|:---|---:|---:|---:|
| E5 · raw | 93.19 (999/1072) | 97.57 (1046/1072) | 98.69 (1058/1072) |
| E5 · query | 97.01 (1040/1072) | 99.63 (1068/1072) | 99.91 (1071/1072) |
| MiniLM | 70.71 (758/1072) | 86.38 (926/1072) | 89.55 (960/1072) |
| PubMedBERT | 67.07 (719/1072) | 80.69 (865/1072) | 85.45 (916/1072) |
| SapBERT · XLM-R (CLS) | 85.91 (921/1072) | 93.28 (1000/1072) | 95.34 (1022/1072) |
| Harrier · 0.6B | 76.87 (824/1072) | 87.97 (943/1072) | 90.86 (974/1072) |

**SYNONYM · paired confidence ordering**

| Configuration | Common / all cases | Top-1 similarity AURC ↓ | Top-1 − top-2 margin AURC ↓ |
|:---|---:|---:|---:|
| E5 · raw | 78 / 78 | 0.4280 | 0.4670 |
| E5 · query | 78 / 78 | 0.3948 | 0.4353 |
| MiniLM | 78 / 78 | 0.4581 | 0.5356 |
| PubMedBERT | 78 / 78 | 0.3857 | 0.4407 |
| SapBERT · XLM-R (CLS) | 78 / 78 | 0.3476 | 0.2884 |
| Harrier · 0.6B | 78 / 78 | 0.5013 | 0.5891 |

**PARAPHRASE · paired confidence ordering**

| Configuration | Common / all cases | Top-1 similarity AURC ↓ | Top-1 − top-2 margin AURC ↓ |
|:---|---:|---:|---:|
| E5 · raw | 51 / 51 | 0.2481 | 0.2761 |
| E5 · query | 51 / 51 | 0.1570 | 0.1900 |
| MiniLM | 51 / 51 | 0.1991 | 0.2895 |
| PubMedBERT | 51 / 51 | 0.1938 | 0.2774 |
| SapBERT · XLM-R (CLS) | 51 / 51 | 0.0538 | 0.0617 |
| Harrier · 0.6B | 51 / 51 | 0.1936 | 0.1831 |

**TYPO · paired confidence ordering**

| Configuration | Common / all cases | Top-1 similarity AURC ↓ | Top-1 − top-2 margin AURC ↓ |
|:---|---:|---:|---:|
| E5 · raw | 1072 / 1072 | 0.0153 | 0.0066 |
| E5 · query | 1072 / 1072 | 0.0078 | 0.0022 |
| MiniLM | 1072 / 1072 | 0.1501 | 0.1092 |
| PubMedBERT | 1072 / 1072 | 0.1606 | 0.1356 |
| SapBERT · XLM-R (CLS) | 1072 / 1072 | 0.0351 | 0.0262 |
| Harrier · 0.6B | 1072 / 1072 | 0.0808 | 0.0680 |

**ALL_NON_EXACT · paired confidence ordering**

| Configuration | Common / all cases | Top-1 similarity AURC ↓ | Top-1 − top-2 margin AURC ↓ |
|:---|---:|---:|---:|
| E5 · raw | 1218 / 1218 | 0.0377 | 0.0257 |
| E5 · query | 1218 / 1218 | 0.0286 | 0.0184 |
| MiniLM | 1218 / 1218 | 0.1730 | 0.1412 |
| PubMedBERT | 1218 / 1218 | 0.1804 | 0.1619 |
| SapBERT · XLM-R (CLS) | 1218 / 1218 | 0.0540 | 0.0400 |
| Harrier · 0.6B | 1218 / 1218 | 0.1025 | 0.0952 |

## EXACT controls — source fixed thresholds

**Correct mapping recall (%)**

| Configuration | EXACT · n=894 |
|:---|---:|
| E5 · raw | 100.00 (894/894) |
| E5 · query | 100.00 (894/894) |
| MiniLM | 100.00 (894/894) |
| PubMedBERT | 100.00 (894/894) |
| SapBERT · XLM-R (CLS) | 100.00 (894/894) |
| Harrier · 0.6B | 2.35 (21/894) |

## Appendix — fixed thresholds, full exploratory dataset

Includes development cases. Use the shared test tables above to compare threshold policies.

**Top-1 accuracy (%)**

| Configuration | SYNONYM · n=243 | PARAPHRASE · n=151 | TYPO · n=3,576 |
|:---|---:|---:|---:|
| E5 · raw | 32.51 (79/243) | 54.97 (83/151) | 92.67 (3314/3576) |
| E5 · query | 36.21 (88/243) | 65.56 (99/151) | 96.34 (3445/3576) |
| MiniLM | 28.81 (70/243) | 60.26 (91/151) | 70.83 (2533/3576) |
| PubMedBERT | 37.86 (92/243) | 58.94 (89/151) | 67.51 (2414/3576) |
| SapBERT · XLM-R (CLS) | 50.21 (122/243) | 74.83 (113/151) | 86.38 (3089/3576) |
| Harrier · 0.6B | 33.33 (81/243) | 65.56 (99/151) | 76.87 (2749/3576) |

**Accepted precision (%)**

| Configuration | SYNONYM · n=243 | PARAPHRASE · n=151 | TYPO · n=3,576 |
|:---|---:|---:|---:|
| E5 · raw | 35.61 (73/205) | 66.30 (61/92) | 96.49 (3049/3160) |
| E5 · query | 43.01 (83/193) | 72.58 (90/124) | 97.62 (3071/3146) |
| MiniLM | 71.43 (15/21) | 100.00 (7/7) | 94.67 (444/469) |
| PubMedBERT | 65.22 (15/23) | 100.00 (2/2) | 98.33 (354/360) |
| SapBERT · XLM-R (CLS) | 81.03 (47/58) | 100.00 (12/12) | 99.52 (1240/1246) |
| Harrier · 0.6B | — (0/0) | — (0/0) | 100.00 (58/58) |

**Correct mapping recall (%)**

| Configuration | SYNONYM · n=243 | PARAPHRASE · n=151 | TYPO · n=3,576 |
|:---|---:|---:|---:|
| E5 · raw | 30.04 (73/243) | 40.40 (61/151) | 85.26 (3049/3576) |
| E5 · query | 34.16 (83/243) | 59.60 (90/151) | 85.88 (3071/3576) |
| MiniLM | 6.17 (15/243) | 4.64 (7/151) | 12.42 (444/3576) |
| PubMedBERT | 6.17 (15/243) | 1.32 (2/151) | 9.90 (354/3576) |
| SapBERT · XLM-R (CLS) | 19.34 (47/243) | 7.95 (12/151) | 34.68 (1240/3576) |
| Harrier · 0.6B | 0.00 (0/243) | 0.00 (0/151) | 1.62 (58/3576) |

**Coverage (%)**

| Configuration | SYNONYM · n=243 | PARAPHRASE · n=151 | TYPO · n=3,576 |
|:---|---:|---:|---:|
| E5 · raw | 84.36 (205/243) | 60.93 (92/151) | 88.37 (3160/3576) |
| E5 · query | 79.42 (193/243) | 82.12 (124/151) | 87.98 (3146/3576) |
| MiniLM | 8.64 (21/243) | 4.64 (7/151) | 13.12 (469/3576) |
| PubMedBERT | 9.47 (23/243) | 1.32 (2/151) | 10.07 (360/3576) |
| SapBERT · XLM-R (CLS) | 23.87 (58/243) | 7.95 (12/151) | 34.84 (1246/3576) |
| Harrier · 0.6B | 0.00 (0/243) | 0.00 (0/151) | 1.62 (58/3576) |

**Selective risk (%)**

| Configuration | SYNONYM · n=243 | PARAPHRASE · n=151 | TYPO · n=3,576 |
|:---|---:|---:|---:|
| E5 · raw | 64.39 (132/205) | 33.70 (31/92) | 3.51 (111/3160) |
| E5 · query | 56.99 (110/193) | 27.42 (34/124) | 2.38 (75/3146) |
| MiniLM | 28.57 (6/21) | 0.00 (0/7) | 5.33 (25/469) |
| PubMedBERT | 34.78 (8/23) | 0.00 (0/2) | 1.67 (6/360) |
| SapBERT · XLM-R (CLS) | 18.97 (11/58) | 0.00 (0/12) | 0.48 (6/1246) |
| Harrier · 0.6B | — (0/0) | — (0/0) | 0.00 (0/58) |

**NO_MATCH — rejection performance**

| Configuration | Cases | Rejected correctly | Accepted incorrectly | False acceptance (%) ↓ |
|:---|---:|---:|---:|---:|
| E5 · raw | 56 | 55 | 1 | 1.79 (1/56) |
| E5 · query | 56 | 54 | 2 | 3.57 (2/56) |
| MiniLM | 56 | 56 | 0 | 0.00 (0/56) |
| PubMedBERT | 56 | 56 | 0 | 0.00 (0/56) |
| SapBERT · XLM-R (CLS) | 56 | 56 | 0 | 0.00 (0/56) |
| Harrier · 0.6B | 56 | 56 | 0 | 0.00 (0/56) |

## Metric definitions

- Top-1 accuracy: correct best URI / reference mappings; independent of threshold.
- Accepted precision: correct accepted / all accepted; higher is better.
- Correct mapping recall: correct accepted / reference mappings; higher is better.
- Coverage: accepted / all cases; an operating-point measure, not accuracy.
- Selective risk: wrong accepted / all accepted; lower is better.
- NO_MATCH false acceptance: accepted rejection examples / all rejection examples; lower is better.

Thresholds shown to six decimals; JSON and CSV retain full precision. Counts and case membership are unchanged. Point estimates only; no confidence intervals, significance tests, or clinical validation.

This dataset has already been inspected. This is not a pristine held-out clinical test. EXACT and pending references are controls, excluded from threshold selection.

## Reproducibility

- e5-large-baseline policy status: selected; analysis: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\e5-large-baseline\20261221T113845Z-5142921f\threshold-policies\20261221T133728Z-2250c7fc\threshold-policies.json`; SHA-256: `c7e169a995a55e87690174f9eb062b36f9e343e11295d5884213398baac5d380`
- e5-large-query policy status: selected; analysis: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\e5-large-query\20261221T114640Z-56280d91\threshold-policies\20261221T133913Z-6fdb514c\threshold-policies.json`; SHA-256: `e6782e1bdf8a086251f716248ede1d175048b7cf509e924bfa9dab0e5affd16d`
- minilm policy status: selected; analysis: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\minilm\20261221T115202Z-47e16321\threshold-policies\20261221T134311Z-fe3346d2\threshold-policies.json`; SHA-256: `1de4f57157f9b92e29a0065caeb78869378fc2f43f67ad62cc12d938fb6299c9`
- pubmedbert policy status: selected; analysis: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\pubmedbert\20261221T115521Z-82979e55\threshold-policies\20261221T134401Z-8eae4ddd\threshold-policies.json`; SHA-256: `ca8e1b46ead56bd48740ebe80e5929412c9e74dc34b43d42787de9450edc77a3`
- sapbert-xlmr-cls policy status: selected; analysis: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\sapbert-xlmr-cls\20261221T115724Z-03b2c856\threshold-policies\20261221T134451Z-7ba19a46\threshold-policies.json`; SHA-256: `b7ff7aae359c37ce829ee52e6da6a77f8211ab3dfc4dd64e21f2550df5016590`
- harrier-0-6b policy status: selected; analysis: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\harrier-0-6b\20261221T131429Z-dfaf8048\threshold-policies\20261221T134532Z-b9645923\threshold-policies.json`; SHA-256: `b214318636333254f01560cd7531ef11bd297a97e52604a3f241b4ad5eb2d40c`
- Source run: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\e5-large-baseline\20261221T113845Z-5142921f\semantic-mapping-results.json`
- Source run: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\e5-large-query\20261221T114640Z-56280d91\semantic-mapping-results.json`
- Source run: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\minilm\20261221T115202Z-47e16321\semantic-mapping-results.json`
- Source run: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\pubmedbert\20261221T115521Z-82979e55\semantic-mapping-results.json`
- Source run: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\sapbert-xlmr-cls\20261221T115724Z-03b2c856\semantic-mapping-results.json`
- Source run: `C:\Users\night\Desktop\NeSy\notebooks\benchmarks\semantic-mapping\results\harrier-0-6b\20261221T131429Z-dfaf8048\semantic-mapping-results.json`
- test_file_sha256: `41542bc0bece10c36e21beee3d1607b7deef91f472efc37cec3d401096b804d3`
- ontology_file_sha256: `7d39847da09b8f1d10bf6ea78ff02caf15d8f9f45686ac5d571ac5d412c6238f`
- split_sha256: `c6de60f79c5c33b0ca5981cc0b77669cbc8d63b3420bdd56c134541b3724c8ab`
