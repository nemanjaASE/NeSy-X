# Semantic mapping results

**Configuration:** `sapbert-xlmr-cls`  
**Model:** `cambridgeltl/SapBERT-UMLS-2020AB-all-lang-from-XLMR`  
**Revision:** `47b6bd041ba61311584bb2494edfda5c7d9b719f`  
**Run:** `20261221T115724Z-03b2c856`  
**Fixed threshold:** 0.9  
**Dataset SHA-256:** `41542bc0bece10c36e21beee3d1607b7deef91f472efc37cec3d401096b804d3`  
**Ontology SHA-256:** `7d39847da09b8f1d10bf6ea78ff02caf15d8f9f45686ac5d571ac5d412c6238f`

| Group | Cases | Top-1 accuracy | Accepted precision | Correct mapping recall | Acceptance rate |
|---|---:|---:|---:|---:|---:|
| EXACT | 894 | 100.00% | 100.00% | 100.00% | 100.00% |
| SYNONYM | 243 | 50.21% | 81.03% | 19.34% | 23.87% |
| PARAPHRASE | 151 | 74.83% | 100.00% | 7.95% | 7.95% |
| TYPO | 3576 | 86.38% | 99.52% | 34.68% | 34.84% |

| Group | Cases | Correctly rejected | Incorrectly accepted | False acceptance rate |
|---|---:|---:|---:|---:|
| NO_MATCH | 56 | 56 | 0 | 0.00% |
## Candidate retrieval

| Group | k | Effective k | Hits / evaluated | Recall@k | Missing evidence |
|---|---:|---:|---:|---:|---:|
| EXACT | 1 | 1 | 894 / 894 | 100.00% | 0 |
| EXACT | 3 | 3 | 894 / 894 | 100.00% | 0 |
| EXACT | 5 | 5 | 894 / 894 | 100.00% | 0 |
| SYNONYM | 1 | 1 | 122 / 243 | 50.21% | 0 |
| SYNONYM | 3 | 3 | 157 / 243 | 64.61% | 0 |
| SYNONYM | 5 | 5 | 176 / 243 | 72.43% | 0 |
| PARAPHRASE | 1 | 1 | 113 / 151 | 74.83% | 0 |
| PARAPHRASE | 3 | 3 | 134 / 151 | 88.74% | 0 |
| PARAPHRASE | 5 | 5 | 137 / 151 | 90.73% | 0 |
| TYPO | 1 | 1 | 3089 / 3576 | 86.38% | 0 |
| TYPO | 3 | 3 | 3378 / 3576 | 94.46% | 0 |
| TYPO | 5 | 5 | 3442 / 3576 | 96.25% | 0 |
| ALL_MAPPING | 1 | 1 | 4218 / 4864 | 86.72% | 0 |
| ALL_MAPPING | 3 | 3 | 4563 / 4864 | 93.81% | 0 |
| ALL_MAPPING | 5 | 5 | 4649 / 4864 | 95.58% | 0 |

Threshold independent; NO_MATCH excluded. Each denominator counts cases with enough retained candidates.


## Interpretation

- **Correctness means agreement with the expected ontology concept.** A mapping is counted as correct when its predicted URI matches the reference URI in the dataset. This does not establish whether the system would make a correct clinical decision.
- **The dataset evaluates specific mapping tasks.** EXACT checks the retrieval of ontology labels, while TYPO checks robustness to spelling errors. These controls do not replace evaluation on independently collected patient data. The dataset has already been inspected during development, so these results should be treated as exploratory.
- **Expected answers have different sources.** SYNONYM references follow synonym relations recorded in the ontology. PARAPHRASE and NO_MATCH references were assigned by an AI assistant. Benchmark scores measure agreement with these annotations; they do not verify that the annotations themselves are correct.
- **Read each group separately.** The groups contain different numbers of examples. In pooled TOTAL results, larger groups contribute more than smaller ones. TYPO is the largest group, so strong spelling performance can conceal weaker synonym or paraphrase performance.
- **Similarity is not a probability of correctness.** A cosine similarity of 0.90 does not mean that a mapping has a 90% probability of being correct. The threshold determines whether to accept a candidate; its usefulness must be evaluated against the reference answers.
- **Keep related examples together when selecting a threshold.** Among examples eligible for development/test partitioning, expressions referring to the same concept should stay in the same partition. Otherwise, the threshold could be selected and evaluated using closely related examples, making the evaluation less independent.
