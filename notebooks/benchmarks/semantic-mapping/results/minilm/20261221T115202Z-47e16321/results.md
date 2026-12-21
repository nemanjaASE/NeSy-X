# Semantic mapping results

**Configuration:** `minilm`  
**Model:** `sentence-transformers/all-MiniLM-L6-v2`  
**Revision:** `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`  
**Run:** `20261221T115202Z-47e16321`  
**Fixed threshold:** 0.9  
**Dataset SHA-256:** `41542bc0bece10c36e21beee3d1607b7deef91f472efc37cec3d401096b804d3`  
**Ontology SHA-256:** `7d39847da09b8f1d10bf6ea78ff02caf15d8f9f45686ac5d571ac5d412c6238f`

| Group | Cases | Top-1 accuracy | Accepted precision | Correct mapping recall | Acceptance rate |
|---|---:|---:|---:|---:|---:|
| EXACT | 894 | 100.00% | 100.00% | 100.00% | 100.00% |
| SYNONYM | 243 | 28.81% | 71.43% | 6.17% | 8.64% |
| PARAPHRASE | 151 | 60.26% | 100.00% | 4.64% | 4.64% |
| TYPO | 3576 | 70.83% | 94.67% | 12.42% | 13.12% |

| Group | Cases | Correctly rejected | Incorrectly accepted | False acceptance rate |
|---|---:|---:|---:|---:|
| NO_MATCH | 56 | 56 | 0 | 0.00% |
## Candidate retrieval

| Group | k | Effective k | Hits / evaluated | Recall@k | Missing evidence |
|---|---:|---:|---:|---:|---:|
| EXACT | 1 | 1 | 894 / 894 | 100.00% | 0 |
| EXACT | 3 | 3 | 894 / 894 | 100.00% | 0 |
| EXACT | 5 | 5 | 894 / 894 | 100.00% | 0 |
| SYNONYM | 1 | 1 | 70 / 243 | 28.81% | 0 |
| SYNONYM | 3 | 3 | 101 / 243 | 41.56% | 0 |
| SYNONYM | 5 | 5 | 113 / 243 | 46.50% | 0 |
| PARAPHRASE | 1 | 1 | 91 / 151 | 60.26% | 0 |
| PARAPHRASE | 3 | 3 | 114 / 151 | 75.50% | 0 |
| PARAPHRASE | 5 | 5 | 121 / 151 | 80.13% | 0 |
| TYPO | 1 | 1 | 2533 / 3576 | 70.83% | 0 |
| TYPO | 3 | 3 | 3056 / 3576 | 85.46% | 0 |
| TYPO | 5 | 5 | 3176 / 3576 | 88.81% | 0 |
| ALL_MAPPING | 1 | 1 | 3588 / 4864 | 73.77% | 0 |
| ALL_MAPPING | 3 | 3 | 4165 / 4864 | 85.63% | 0 |
| ALL_MAPPING | 5 | 5 | 4304 / 4864 | 88.49% | 0 |

Threshold independent; NO_MATCH excluded. Each denominator counts cases with enough retained candidates.


## Interpretation

- **Correctness means agreement with the expected ontology concept.** A mapping is counted as correct when its predicted URI matches the reference URI in the dataset. This does not establish whether the system would make a correct clinical decision.
- **The dataset evaluates specific mapping tasks.** EXACT checks the retrieval of ontology labels, while TYPO checks robustness to spelling errors. These controls do not replace evaluation on independently collected patient data. The dataset has already been inspected during development, so these results should be treated as exploratory.
- **Expected answers have different sources.** SYNONYM references follow synonym relations recorded in the ontology. PARAPHRASE and NO_MATCH references were assigned by an AI assistant. Benchmark scores measure agreement with these annotations; they do not verify that the annotations themselves are correct.
- **Read each group separately.** The groups contain different numbers of examples. In pooled TOTAL results, larger groups contribute more than smaller ones. TYPO is the largest group, so strong spelling performance can conceal weaker synonym or paraphrase performance.
- **Similarity is not a probability of correctness.** A cosine similarity of 0.90 does not mean that a mapping has a 90% probability of being correct. The threshold determines whether to accept a candidate; its usefulness must be evaluated against the reference answers.
- **Keep related examples together when selecting a threshold.** Among examples eligible for development/test partitioning, expressions referring to the same concept should stay in the same partition. Otherwise, the threshold could be selected and evaluated using closely related examples, making the evaluation less independent.
