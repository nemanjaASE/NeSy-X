# Semantic mapping results

**Configuration:** `pubmedbert`  
**Model:** `NeuML/pubmedbert-base-embeddings`  
**Revision:** `b79526d6ef3645e0df4530322e266f24c829f5ef`  
**Run:** `20261221T115521Z-82979e55`  
**Fixed threshold:** 0.9  
**Dataset SHA-256:** `41542bc0bece10c36e21beee3d1607b7deef91f472efc37cec3d401096b804d3`  
**Ontology SHA-256:** `7d39847da09b8f1d10bf6ea78ff02caf15d8f9f45686ac5d571ac5d412c6238f`

| Group | Cases | Top-1 accuracy | Accepted precision | Correct mapping recall | Acceptance rate |
|---|---:|---:|---:|---:|---:|
| EXACT | 894 | 100.00% | 100.00% | 100.00% | 100.00% |
| SYNONYM | 243 | 37.86% | 65.22% | 6.17% | 9.47% |
| PARAPHRASE | 151 | 58.94% | 100.00% | 1.32% | 1.32% |
| TYPO | 3576 | 67.51% | 98.33% | 9.90% | 10.07% |

| Group | Cases | Correctly rejected | Incorrectly accepted | False acceptance rate |
|---|---:|---:|---:|---:|
| NO_MATCH | 56 | 56 | 0 | 0.00% |
## Candidate retrieval

| Group | k | Effective k | Hits / evaluated | Recall@k | Missing evidence |
|---|---:|---:|---:|---:|---:|
| EXACT | 1 | 1 | 894 / 894 | 100.00% | 0 |
| EXACT | 3 | 3 | 894 / 894 | 100.00% | 0 |
| EXACT | 5 | 5 | 894 / 894 | 100.00% | 0 |
| SYNONYM | 1 | 1 | 92 / 243 | 37.86% | 0 |
| SYNONYM | 3 | 3 | 129 / 243 | 53.09% | 0 |
| SYNONYM | 5 | 5 | 146 / 243 | 60.08% | 0 |
| PARAPHRASE | 1 | 1 | 89 / 151 | 58.94% | 0 |
| PARAPHRASE | 3 | 3 | 113 / 151 | 74.83% | 0 |
| PARAPHRASE | 5 | 5 | 124 / 151 | 82.12% | 0 |
| TYPO | 1 | 1 | 2414 / 3576 | 67.51% | 0 |
| TYPO | 3 | 3 | 2908 / 3576 | 81.32% | 0 |
| TYPO | 5 | 5 | 3053 / 3576 | 85.37% | 0 |
| ALL_MAPPING | 1 | 1 | 3489 / 4864 | 71.73% | 0 |
| ALL_MAPPING | 3 | 3 | 4044 / 4864 | 83.14% | 0 |
| ALL_MAPPING | 5 | 5 | 4217 / 4864 | 86.70% | 0 |

Threshold independent; NO_MATCH excluded. Each denominator counts cases with enough retained candidates.


## Interpretation

- **Correctness means agreement with the expected ontology concept.** A mapping is counted as correct when its predicted URI matches the reference URI in the dataset. This does not establish whether the system would make a correct clinical decision.
- **The dataset evaluates specific mapping tasks.** EXACT checks the retrieval of ontology labels, while TYPO checks robustness to spelling errors. These controls do not replace evaluation on independently collected patient data. The dataset has already been inspected during development, so these results should be treated as exploratory.
- **Expected answers have different sources.** SYNONYM references follow synonym relations recorded in the ontology. PARAPHRASE and NO_MATCH references were assigned by an AI assistant. Benchmark scores measure agreement with these annotations; they do not verify that the annotations themselves are correct.
- **Read each group separately.** The groups contain different numbers of examples. In pooled TOTAL results, larger groups contribute more than smaller ones. TYPO is the largest group, so strong spelling performance can conceal weaker synonym or paraphrase performance.
- **Similarity is not a probability of correctness.** A cosine similarity of 0.90 does not mean that a mapping has a 90% probability of being correct. The threshold determines whether to accept a candidate; its usefulness must be evaluated against the reference answers.
- **Keep related examples together when selecting a threshold.** Among examples eligible for development/test partitioning, expressions referring to the same concept should stay in the same partition. Otherwise, the threshold could be selected and evaluated using closely related examples, making the evaluation less independent.
