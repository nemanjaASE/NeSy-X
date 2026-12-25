# Uncertainty Quantification Module (UQM)

**English** | [Srpski](README.sr.md)

The UQM assesses how far the result of one case can be trusted. It sits between
disease inference (`03-inference-and-scoring.ipynb`) and the XAI explanation.
It never changes the ranking and does not turn scores into probabilities. It
works in four steps (**Check**, **Grade**, **Decide**, **Ask**), and each step
produces one field of the result.

```python
from shared import uqm

result = uqm.assess(mapping_trace, inference_result)
```

The `shared/uqm/` package is pure: no files, models or database. The pipeline and the
benchmarks use the same function. Pipeline notebook
[`04-uncertainty-quantification.ipynb`](../../pipeline/execution/04-uncertainty-quantification.ipynb)
reads both files, calls `assess` and saves the result, with the input file
fingerprints and a timestamp, to `results/uncertainty-quantification/uqm_result.json`.

## Modules

| Module | Responsibility |
|---|---|
| `policy.py` + `policy.json` | Rule version and thresholds; validation of the policy file. |
| `documents.py` | Input and output schemas; checks that the two inputs describe the same case. |
| `context.py` | Values derived once per case (leading disease, accepted mappings, uncertain readings). |
| `sensitivity.py` | Whether another reading of a finding would change the leading disease. |
| `checks.py` | Step 1: the seven checks C1–C7; each returns reasons or `None` when it cannot be evaluated. |
| `reasons.py` | Step 2: reasons and their severities. |
| `assessment.py` | Step 3: the status decision; `assess`, the entry point. |
| `follow_up.py` | Step 4: follow-up questions. |
| `report.py` | HTML reports for pipeline notebook 04. |
| `benchmark/` | The [UQM benchmark](../../benchmarks/uqm/README.md). |

## Input

| Source | Document | What the UQM reads |
|---|---|---|
| Semantic mapping (02) | `mapping_trace.json` (`semantic-mapping-trace-v2`) | Every finding: polarity, accepted or abstained, similarity, applied threshold, margin to the next candidate; polarity conflicts. |
| Disease inference (03) | `inference_result.json` (`disease-inference-result-v1`) | Included diseases with scores, rank intervals and matched/missing symptoms; excluded diseases with blocking symptoms. |
| Knowledge graph (via 03) | `inference_result.json` → `knowledge.symptom_disease_counts` (`{uri: n}`) and `knowledge.symptom_weights` (`{label: IC weight}`) | How many diseases each recognised symptom is linked to, and the IC weight of every candidate concept in the mapping trace. Notebook 03 queries both in the same connection as the ranking. Without the counts, unexplained symptoms linked to no disease are not named; without the weights, mapping reasons cannot be tested against the ranking and stay medium. `assess(..., knowledge=...)` can override both. |

Both documents must describe the same case: equal `case_id` and the same
accepted present and absent symptoms. Otherwise `assess` raises `ValueError`.

## Four steps

![The four UQM steps](../../../docs/assets/images/uqm-workflow.svg)

| Step | What it does | Output |
|---|---|---|
| 1 · Check | Runs the seven checks C1–C7 on the case. | `checks`: `passed`, `flagged` or `not_checked` |
| 2 · Grade | Turns every flag into a reason with a severity. | `reasons`, most severe first |
| 3 · Decide | Applies the status rules in order. | `status` |
| 4 · Ask | Suggests symptoms whose answers could confirm or change the result. | `follow_up` |

### Step 1 · Check

| ID | Check | Reason when it is flagged | Severity |
|---|---|---|---|
| C1 | `recognition` | `unrecognised_symptom`: a finding was not mapped and not used. `unrecognised_together`: several unrecognised findings that could change the leader only together. | medium if another reading could change the leader, low otherwise; `unrecognised_together` is medium |
| C2 | `mapping_confidence` | `uncertain_mapping`: similarity barely above the threshold, or the next candidate almost as close. | medium if another reading could change the leader, low otherwise |
| C3 | `polarity_conflicts` | `polarity_conflict`: a symptom reported both present and absent. | high |
| C4 | `lead` | `small_lead`: the leader is only slightly ahead of the next disease. | medium |
| C5 | `evidence_amount` | `little_evidence`: the leader matches only a few symptoms. | medium |
| C6 | `exclusions` | `exclusion_changes_leader`: a disease ruled out by an absent symptom that is uncertain under C2 would outrank the leader. An exclusion by a confidently read absent symptom is justified and is not a reason. | high |
| C7 | `explained_symptoms` | `unexplained_symptoms`: reported symptoms that the leader does not have; those linked to no disease in the graph are named separately (`linked_to_no_disease`). | low |

C5 and C7 are `not_checked` when no disease is suggested, and C4 also when
several diseases share the top score.

### Step 2 · Grade

| Severity | Meaning | Effect on the status |
|---|---|---|
| High | The suggested disease may be the wrong one. | Prevents Reliable. |
| Medium | The suggestion stands, but it is weaker than it appears. | Prevents Reliable. |
| Low | Worth knowing; no reason to doubt the suggestion. | None. |

Every reason has `id`, `severity`, a readable `message` and `evidence` taken
from the input documents.

**Could another reading change the leader?** An unrecognised or uncertainly
read finding (C1, C2) matters only if its reading could change the answer. For
such a finding the UQM re-scores the diseases of the inference result under
every other reading: no concept (for an accepted finding) or each other
candidate stored in the trace, applied as present or absent according to the
finding's polarity. The reason is medium when some reading makes another
disease lead (or none), and low otherwise; its evidence records
`could_change_leader`, the reading and the new leader. When several findings
are unrecognised and none changes the leader alone, they are also read
together as their closest concepts (`unrecognised_together`).

The re-scoring uses the IC weights in `knowledge.symptom_weights` and covers only
diseases listed in the inference result; a disease with fewer than `min_match`
matching symptoms is not listed and cannot be considered. The test needs a
single leader; otherwise the reason stays medium. A misreading whose candidates
are all wrong concepts cannot be detected this way.

### Step 3 · Decide

The first rule that applies sets the status. Rules 1 and 2 read the inference
result directly; they are not checks.

1. No disease suggested → **Insufficient evidence**
2. Several diseases share the top score → **Cannot distinguish**
3. Any high or medium reason → **Uncertain**
4. Otherwise → **Reliable**

### Step 4 · Ask

| Type | When |
|---|---|
| `confirm_absent` | C6 is flagged: an uncertain absent symptom ruled out a disease that would otherwise lead. |
| `support_leader` | Status Uncertain: unreported symptoms of the leading disease. |
| `distinguish` | Symptoms that only one of the tied (or closely following, C4) diseases has. |
| `knowledge_limit` | The tied diseases have identical symptom lists; nothing can separate them. |

## Policy

Thresholds and the rule version are stored in `shared/uqm/policy.json`
(`uqm-rules-v4`); the checks, severities and status order are fixed in
`checks.py`, `reasons.py` and `assessment.py`.

| Setting | Used by |
|---|---|
| `borderline_acceptance`, `ambiguous_mapping_margin` | C2, for present symptoms. |
| `absent_borderline_acceptance`, `absent_ambiguous_mapping_margin` | C2, for absent symptoms; also C6 (an exclusion is a reason only when its absent symptom is uncertain under these thresholds). |
| `small_relative_lead` | C4. |
| `few_matched_symptoms` | C5. |
| `max_follow_up_symptoms` | Step 4: symptoms per question and diseases compared. Does not affect the status. |

Absent symptoms have separate limits because a misread absent symptom removes a
disease from the ranking, while a misread present symptom only changes a score.

The current values were set as follows; the test part of the benchmark was not
used:

| Thresholds | Value | How were they set? |
|---|---|---|
| C2, present symptoms | 0.005 and 0.005 | Selected on the development part of the [UQM benchmark](../../benchmarks/uqm/README.md). |
| C5 | 3 | Selected in the same way. |
| C4 | 0.15 | By judgement: the selection criterion alone would switch the check off. |
| C2 and C6, absent symptoms | 0.02 and 0.03 | By judgement; tested on misread absent symptoms. |

Thresholds on similarity and margin depend on the mapping model and its encoding
settings. The version is not updated automatically; change it by hand whenever a
value changes.

## Output (`uqm-result-v1`)

`case_id`, `inputs` (mapping trace fingerprint, query fingerprint, whether
knowledge was available), `policy` (version, status, thresholds), `status`,
`status_label`, `status_description`, `leading` (disease(s) with rank 1),
`alternatives` (up to three next diseases), `reasons` (sorted by severity),
`checks` (`passed`, `flagged` or `not_checked`) and `follow_up`. Notebook 04
adds `created_at` and `sources` (input paths and the SHA-256 of the inference
result).

## Not in scope

The UQM does not correct mappings, re-rank diseases, or estimate the reliability
of the LLM symptom extraction (notebook 01).
