# Pipeline semantic mapping trace

**English** | [Srpski](trace.sr.md)

The pipeline notebook `pipeline/execution/02-semantic-mapping.ipynb` uses
`matching.map_findings` for candidate ranking and `trace.py`
for descriptive provenance. Run the notebook from the beginning after restarting
its kernel. The current policy remains top-1 cosine similarity with manual
cutoffs of 0.90 for present and 0.95 for absent findings. Neither top-k nor margin changes acceptance.

## Case

`case_id` and `original_input` come from `extracted_symptoms.json`, saved by notebook 01.
`extraction` records the path of that file and its SHA-256.

## Candidate records

`map_findings(..., top_k=5)` retains up to five distinct concept URIs, including
for rejected findings. Candidates contain `rank`, `uri`, `label`, and an
unrounded `similarity`. Exact score ties retain catalogue order, preserving the
previous `argmax` rule. The pipeline catalogue is loaded in URI order.

`mapping_margin` is the first score minus the second retained score. It is null
when fewer than two candidates are retained (including an explicit `top_k=1`).
The top-k list is not a calibrated prediction set. A small margin is a candidate
uncertainty signal whose error-detection performance requires evaluation.

The mapping function returns `decision` (`accepted` or `abstained`),
`decision_reason`, `is_match`, and `applied_threshold` together. The notebook
does not overwrite them. An abstained finding is unresolved;
it is not converted into an absent symptom. Polarity is independent of acceptance.
No review queue, automatic conflict resolution, or cost-sensitive utility policy is added.

## Policy and encoder provenance

`decision_policy` records `policy_id`, score, operator, and the threshold under
each polarity name. Its source is `manual_reference`; benchmark run and
selection-artifact path/hash fields are null. They must not be populated with an
unrelated benchmark run.

`manual_threshold_policy(threshold)` and `map_findings(..., threshold=...)`
accept either a finite scalar in [-1, 1], or a complete mapping with exactly
`present` and `absent` keys. Booleans, non-numeric values, NaN, infinities,
out-of-range cutoffs and incomplete mappings raise ValueError. Validation is
shared through `resolve_thresholds` and also applies to an empty case.

- A scalar supplies one cutoff for all findings. It preserves benchmark calls
  that do not carry a `kind` field.
- A mapping requires every finding to carry `kind="present"` or `kind="absent"`.
  The mapper uses that finding's cutoff for both acceptance and its trace fields.
- `polarity_mode` is `shared_threshold` when the resolved values are equal and
  `polarity_specific_thresholds` when they differ.

For example, with cutoffs `{ "present": 0.90, "absent": 0.95 }`, a score of
0.93 is accepted for a present finding and abstained for an absent finding.
Equality with the applicable threshold is accepted. These numbers illustrate
the rule, not an empirically validated policy. The notebook
uses the same two cutoffs. Change configuration and rerun rather than modifying trace
fields or a constructed policy manually.

`input_encoder` records the model name, requested revision, supplied encoding
arguments, active prompt, maximum sequence length, module types, pooling settings
when exposed, and package versions. An observed backbone commit identifies the
backbone only. The notebook pins `EMBEDDING_REVISION` to
`3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3`, the commit used by the benchmark
`e5-large` configurations; `EMBEDDING_REVISION=None` would be recorded as
explicitly unpinned. With empty input, the model is not loaded and unavailable
metadata remains null.

`INPUT_ENCODING={}` preserves the prior input-encoding defaults. It does not
automatically adopt the benchmark's `query: ` prefix. Stored Neo4j embedding
provenance and input/catalogue compatibility remain unverified: a matching
dimension or fingerprint does not verify how the stored vectors were generated.

## Candidate catalogue filter

All `Symptom` nodes are loaded and validated, then concepts whose label satisfies
`label.strip().casefold().startswith('obsolete ')` are excluded before ranking.
`semantic_mapping.is_obsolete_label` implements this rule, which is the same rule
recorded in the benchmark `dataset-manifest.json`. Obsolete nodes in the graph
have no `RO_0002452` disease links and no imported replacement concept, so a
mapping to one could not affect inference. The label prefix is used because the
formal `owl:deprecated` flag is not present in Neo4j.

`ontology.source.candidate_filter` records `rule`, `loaded_count`,
`excluded_count`, `retained_count` and `excluded_uris_sha256`: the SHA-256 of the
compact JSON array (separators `(',', ':')`) of excluded URIs sorted ascending.
The catalogue and index fingerprints below describe the **retained** candidates.

## Catalogue and index fingerprints

Both hashes use SHA-256. The compact JSON encoding below uses UTF-8,
`ensure_ascii=False`, sorted object keys, separators `(',', ':')`, and no NaN.

- `catalogue_sha256`: hash of compact JSON
  `{"format":"uri-label-catalogue-v1","concepts":[{"uri":...,"label":...},...]}`,
  with concepts sorted by URI.
- `index_sha256`: hash of compact JSON header, one LF byte, and matrix bytes.
  The header contains `format="ordered-cosine-index-v1"`, concepts in the
  **loaded order**, matrix shape, `dtype="<f8"`, and `order="C"`.
  Matrix bytes are C-order little-endian float64 values aligned with that order.

Aligned row reordering preserves the catalogue identity but changes the index
identity. Vector changes affect only the index hash; URI/label changes affect
both. These hashes cover the symptom catalogue and vectors, not disease edges,
weights, or the entire Neo4j database. Fingerprints do not archive their inputs.
They differ from the benchmark's hashes of exact JSON file bytes; compare only
identities generated with the same documented hash format.

## Export compatibility

`mapping_trace.json` uses `semantic-mapping-trace-v2`. Its original top-level
threshold, model, input, match, count, and conflict fields remain present, with
new `decision_policy`, `ontology`, `input_encoder`, and `retrieval` blocks.
Shared implementation hashes identify source files on disk at export time.
The compatibility field `threshold` is a scalar only for equal polarity cutoffs;
it is null when the cutoffs differ. Use `decision_policy.thresholds` or each
match's `applied_threshold` to interpret such a run. The operator remains `>=`.

`matched_symptoms.json` uses `matched-symptoms-v2`. It preserves
`present_symptoms` and `absent_symptoms` as label lists. The additional
`present_concepts` and `absent_concepts` lists contain URI/label pairs.
Notebook 03 still reads labels, so duplicate-label validation remains necessary.
URI-based inference requires a coordinated change to that notebook and Cypher.

Both documents share a newly generated `case_id` per export. `mapping_sha256`
links the inference-input document to the exact trace bytes. Fixed output paths
are overwritten on later exports; they are latest-case files, not an archive.
No existing output is rewritten merely by updating the notebook's source code.

Notebook 01 now retains candidates and margin in schema 3.1 benchmark
exports and evaluates exploratory cost-sensitive policies; see [the protocol](benchmark/threshold-policies.md).
Historical schema 3.0 exports remain top-1 records and cannot supply a missing
top-2 score. The expression benchmark has no polarity annotation and does not
automatically change this pipeline's threshold policy.

## Offline regression checks

From the `notebooks` directory, using its Python environment:

```text
python -m unittest discover -s shared/tests -t . -p test_matching_and_trace.py -v
```

Checks cover top-1 behaviour, tie ordering, polarity-specific and boundary
decisions, scalar benchmark compatibility, invalid policies, catalogue fingerprints,
and complete notebook exports using controlled vectors and mocked model/database
adapters. They do not validate a live Neo4j encoder or clinical mapping quality.
