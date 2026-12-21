# Semantic mapping results

**Configuration:** `e5-large-query`  
**Model:** `intfloat/multilingual-e5-large`  
**Revision:** `3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3`  
**Run:** `20261221T114640Z-56280d91`  
**Fixed threshold:** 0.9  
**Dataset SHA-256:** `41542bc0bece10c36e21beee3d1607b7deef91f472efc37cec3d401096b804d3`  
**Ontology SHA-256:** `7d39847da09b8f1d10bf6ea78ff02caf15d8f9f45686ac5d571ac5d412c6238f`

| Group | Cases | Top-1 accuracy | Accepted precision | Correct mapping recall | Acceptance rate |
|---|---:|---:|---:|---:|---:|
| EXACT | 894 | 100.00% | 100.00% | 100.00% | 100.00% |
| SYNONYM | 243 | 36.21% | 43.01% | 34.16% | 79.42% |
| PARAPHRASE | 151 | 65.56% | 72.58% | 59.60% | 82.12% |
| TYPO | 3576 | 96.34% | 97.62% | 85.88% | 87.98% |

| Group | Cases | Correctly rejected | Incorrectly accepted | False acceptance rate |
|---|---:|---:|---:|---:|
| NO_MATCH | 56 | 54 | 2 | 3.57% |
## Candidate retrieval

| Group | k | Effective k | Hits / evaluated | Recall@k | Missing evidence |
|---|---:|---:|---:|---:|---:|
| EXACT | 1 | 1 | 894 / 894 | 100.00% | 0 |
| EXACT | 3 | 3 | 894 / 894 | 100.00% | 0 |
| EXACT | 5 | 5 | 894 / 894 | 100.00% | 0 |
| SYNONYM | 1 | 1 | 88 / 243 | 36.21% | 0 |
| SYNONYM | 3 | 3 | 117 / 243 | 48.15% | 0 |
| SYNONYM | 5 | 5 | 134 / 243 | 55.14% | 0 |
| PARAPHRASE | 1 | 1 | 99 / 151 | 65.56% | 0 |
| PARAPHRASE | 3 | 3 | 121 / 151 | 80.13% | 0 |
| PARAPHRASE | 5 | 5 | 128 / 151 | 84.77% | 0 |
| TYPO | 1 | 1 | 3445 / 3576 | 96.34% | 0 |
| TYPO | 3 | 3 | 3553 / 3576 | 99.36% | 0 |
| TYPO | 5 | 5 | 3570 / 3576 | 99.83% | 0 |
| ALL_MAPPING | 1 | 1 | 4526 / 4864 | 93.05% | 0 |
| ALL_MAPPING | 3 | 3 | 4685 / 4864 | 96.32% | 0 |
| ALL_MAPPING | 5 | 5 | 4726 / 4864 | 97.16% | 0 |

Threshold independent; NO_MATCH excluded. Each denominator counts cases with enough retained candidates.


## Interpretation

- **Correctness means agreement with the expected ontology concept.** A mapping is counted as correct when its predicted URI matches the reference URI in the dataset. This does not establish whether the system would make a correct clinical decision.
- **The dataset evaluates specific mapping tasks.** EXACT checks the retrieval of ontology labels, while TYPO checks robustness to spelling errors. These controls do not replace evaluation on independently collected patient data. The dataset has already been inspected during development, so these results should be treated as exploratory.
- **Expected answers have different sources.** SYNONYM references follow synonym relations recorded in the ontology. PARAPHRASE and NO_MATCH references were assigned by an AI assistant. Benchmark scores measure agreement with these annotations; they do not verify that the annotations themselves are correct.
- **Read each group separately.** The groups contain different numbers of examples. In pooled TOTAL results, larger groups contribute more than smaller ones. TYPO is the largest group, so strong spelling performance can conceal weaker synonym or paraphrase performance.
- **Similarity is not a probability of correctness.** A cosine similarity of 0.90 does not mean that a mapping has a 90% probability of being correct. The threshold determines whether to accept a candidate; its usefulness must be evaluated against the reference answers.
- **Keep related examples together when selecting a threshold.** Among examples eligible for development/test partitioning, expressions referring to the same concept should stay in the same partition. Otherwise, the threshold could be selected and evaluated using closely related examples, making the evaluation less independent.
