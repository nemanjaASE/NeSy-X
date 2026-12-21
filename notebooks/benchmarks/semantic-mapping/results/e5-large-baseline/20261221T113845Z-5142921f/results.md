# Semantic mapping results

**Configuration:** `e5-large-baseline`  
**Model:** `intfloat/multilingual-e5-large`  
**Revision:** `3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3`  
**Run:** `20261221T113845Z-5142921f`  
**Fixed threshold:** 0.9  
**Dataset SHA-256:** `41542bc0bece10c36e21beee3d1607b7deef91f472efc37cec3d401096b804d3`  
**Ontology SHA-256:** `7d39847da09b8f1d10bf6ea78ff02caf15d8f9f45686ac5d571ac5d412c6238f`

| Group | Cases | Top-1 accuracy | Accepted precision | Correct mapping recall | Acceptance rate |
|---|---:|---:|---:|---:|---:|
| EXACT | 894 | 100.00% | 100.00% | 100.00% | 100.00% |
| SYNONYM | 243 | 32.51% | 35.61% | 30.04% | 84.36% |
| PARAPHRASE | 151 | 54.97% | 66.30% | 40.40% | 60.93% |
| TYPO | 3576 | 92.67% | 96.49% | 85.26% | 88.37% |

| Group | Cases | Correctly rejected | Incorrectly accepted | False acceptance rate |
|---|---:|---:|---:|---:|
| NO_MATCH | 56 | 55 | 1 | 1.79% |
## Candidate retrieval

| Group | k | Effective k | Hits / evaluated | Recall@k | Missing evidence |
|---|---:|---:|---:|---:|---:|
| EXACT | 1 | 1 | 894 / 894 | 100.00% | 0 |
| EXACT | 3 | 3 | 894 / 894 | 100.00% | 0 |
| EXACT | 5 | 5 | 894 / 894 | 100.00% | 0 |
| SYNONYM | 1 | 1 | 79 / 243 | 32.51% | 0 |
| SYNONYM | 3 | 3 | 105 / 243 | 43.21% | 0 |
| SYNONYM | 5 | 5 | 121 / 243 | 49.79% | 0 |
| PARAPHRASE | 1 | 1 | 83 / 151 | 54.97% | 0 |
| PARAPHRASE | 3 | 3 | 108 / 151 | 71.52% | 0 |
| PARAPHRASE | 5 | 5 | 116 / 151 | 76.82% | 0 |
| TYPO | 1 | 1 | 3314 / 3576 | 92.67% | 0 |
| TYPO | 3 | 3 | 3477 / 3576 | 97.23% | 0 |
| TYPO | 5 | 5 | 3516 / 3576 | 98.32% | 0 |
| ALL_MAPPING | 1 | 1 | 4370 / 4864 | 89.84% | 0 |
| ALL_MAPPING | 3 | 3 | 4584 / 4864 | 94.24% | 0 |
| ALL_MAPPING | 5 | 5 | 4647 / 4864 | 95.54% | 0 |

Threshold independent; NO_MATCH excluded. Each denominator counts cases with enough retained candidates.


## Interpretation

- **Correctness means agreement with the expected ontology concept.** A mapping is counted as correct when its predicted URI matches the reference URI in the dataset. This does not establish whether the system would make a correct clinical decision.
- **The dataset evaluates specific mapping tasks.** EXACT checks the retrieval of ontology labels, while TYPO checks robustness to spelling errors. These controls do not replace evaluation on independently collected patient data. The dataset has already been inspected during development, so these results should be treated as exploratory.
- **Expected answers have different sources.** SYNONYM references follow synonym relations recorded in the ontology. PARAPHRASE and NO_MATCH references were assigned by an AI assistant. Benchmark scores measure agreement with these annotations; they do not verify that the annotations themselves are correct.
- **Read each group separately.** The groups contain different numbers of examples. In pooled TOTAL results, larger groups contribute more than smaller ones. TYPO is the largest group, so strong spelling performance can conceal weaker synonym or paraphrase performance.
- **Similarity is not a probability of correctness.** A cosine similarity of 0.90 does not mean that a mapping has a 90% probability of being correct. The threshold determines whether to accept a candidate; its usefulness must be evaluated against the reference answers.
- **Keep related examples together when selecting a threshold.** Among examples eligible for development/test partitioning, expressions referring to the same concept should stay in the same partition. Otherwise, the threshold could be selected and evaluated using closely related examples, making the evaluation less independent.
