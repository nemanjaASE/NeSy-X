# Semantic mapping results

**Configuration:** `harrier-0-6b`  
**Model:** `microsoft/harrier-oss-v1-0.6b`  
**Revision:** `f9b9dc8d367d443f2479d27aa5d8d2850c0774ee`  
**Run:** `20261221T131429Z-dfaf8048`  
**Fixed threshold:** 0.9  
**Dataset SHA-256:** `41542bc0bece10c36e21beee3d1607b7deef91f472efc37cec3d401096b804d3`  
**Ontology SHA-256:** `7d39847da09b8f1d10bf6ea78ff02caf15d8f9f45686ac5d571ac5d412c6238f`

| Group | Cases | Top-1 accuracy | Accepted precision | Correct mapping recall | Acceptance rate |
|---|---:|---:|---:|---:|---:|
| EXACT | 894 | 88.59% | 100.00% | 2.35% | 2.35% |
| SYNONYM | 243 | 33.33% | — | 0.00% | 0.00% |
| PARAPHRASE | 151 | 65.56% | — | 0.00% | 0.00% |
| TYPO | 3576 | 76.87% | 100.00% | 1.62% | 1.62% |

| Group | Cases | Correctly rejected | Incorrectly accepted | False acceptance rate |
|---|---:|---:|---:|---:|
| NO_MATCH | 56 | 56 | 0 | 0.00% |
## Candidate retrieval

| Group | k | Effective k | Hits / evaluated | Recall@k | Missing evidence |
|---|---:|---:|---:|---:|---:|
| EXACT | 1 | 1 | 792 / 894 | 88.59% | 0 |
| EXACT | 3 | 3 | 852 / 894 | 95.30% | 0 |
| EXACT | 5 | 5 | 864 / 894 | 96.64% | 0 |
| SYNONYM | 1 | 1 | 81 / 243 | 33.33% | 0 |
| SYNONYM | 3 | 3 | 135 / 243 | 55.56% | 0 |
| SYNONYM | 5 | 5 | 157 / 243 | 64.61% | 0 |
| PARAPHRASE | 1 | 1 | 99 / 151 | 65.56% | 0 |
| PARAPHRASE | 3 | 3 | 124 / 151 | 82.12% | 0 |
| PARAPHRASE | 5 | 5 | 135 / 151 | 89.40% | 0 |
| TYPO | 1 | 1 | 2749 / 3576 | 76.87% | 0 |
| TYPO | 3 | 3 | 3153 / 3576 | 88.17% | 0 |
| TYPO | 5 | 5 | 3252 / 3576 | 90.94% | 0 |
| ALL_MAPPING | 1 | 1 | 3721 / 4864 | 76.50% | 0 |
| ALL_MAPPING | 3 | 3 | 4264 / 4864 | 87.66% | 0 |
| ALL_MAPPING | 5 | 5 | 4408 / 4864 | 90.62% | 0 |

Threshold independent; NO_MATCH excluded. Each denominator counts cases with enough retained candidates.


## Interpretation

- **Correctness means agreement with the expected ontology concept.** A mapping is counted as correct when its predicted URI matches the reference URI in the dataset. This does not establish whether the system would make a correct clinical decision.
- **The dataset evaluates specific mapping tasks.** EXACT checks the retrieval of ontology labels, while TYPO checks robustness to spelling errors. These controls do not replace evaluation on independently collected patient data. The dataset has already been inspected during development, so these results should be treated as exploratory.
- **Expected answers have different sources.** SYNONYM references follow synonym relations recorded in the ontology. PARAPHRASE and NO_MATCH references were assigned by an AI assistant. Benchmark scores measure agreement with these annotations; they do not verify that the annotations themselves are correct.
- **Read each group separately.** The groups contain different numbers of examples. In pooled TOTAL results, larger groups contribute more than smaller ones. TYPO is the largest group, so strong spelling performance can conceal weaker synonym or paraphrase performance.
- **Similarity is not a probability of correctness.** A cosine similarity of 0.90 does not mean that a mapping has a 90% probability of being correct. The threshold determines whether to accept a candidate; its usefulness must be evaluated against the reference answers.
- **Keep related examples together when selecting a threshold.** Among examples eligible for development/test partitioning, expressions referring to the same concept should stay in the same partition. Otherwise, the threshold could be selected and evaluated using closely related examples, making the evaluation less independent.
