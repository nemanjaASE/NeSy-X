# UQM benchmark

**English** | [Srpski](README.sr.md)

[Back to benchmarks](../README.md)

This benchmark evaluates the Uncertainty Quantification Module (UQM): whether
its status separates results that can be trusted from results that cannot. The
single-case pipeline notebook
[`04-uncertainty-quantification.ipynb`](../../pipeline/execution/04-uncertainty-quantification.ipynb)
uses the same module, `shared/uqm/`.

## Run order

1. `00-build-cases.ipynb` (no database, no model). Builds test cases with a
   known answer from the frozen disease snapshot and the semantic-mapping
   dataset, and checks that the configured mapping run covers every expression.
   `OVERWRITE = False` protects existing cases. The cases file is not stored in
   git; after cloning, run this notebook once to restore it. It must match the
   fingerprint in the manifest.
2. `01-uqm-benchmark.ipynb` (no database, no model). Maps every expression
   using the saved mapping run and the polarity thresholds of the configuration,
   ranks the diseases on the snapshot, runs the UQM and compares the answer with
   the target. Evaluates one part per run: `development` while the UQM thresholds are
   being selected, `test` only once, for the final result.
3. `02-limit-selection.ipynb` (no database, no model). Tries other values of the
   UQM thresholds on the development part, selects one setting with a fixed
   criterion and tests it on misread absent symptoms. It does not change the UQM rules.

## Layout

- `datasets/uqm-cases.json`: target diseases (part, symptom count, closest competitor) and all cases; not stored in git.
- `datasets/dataset-manifest.json`: build parameters, source fingerprints, statistics and the cases fingerprint.
- `configs/<name>.json`: the mapping configuration and saved run to use, mapping thresholds by polarity and `min_match`.
- `results/<config>/<run_id>/results.md`: part evaluated, rule version, thresholds and all summaries.
- `results/<config>/<run_id>/uqm-benchmark-results.json`: the same summaries, fingerprints (cases, mapping run, UQM rules, implementation) and a compact record per case; not stored in git.
- `limit-selection/<config>/<run_id>/`: `results.md` and `limit-selection.json` of notebook 02.

## Answers and figures

Each case's ranking is compared with its target: **correct** (the target alone
ranks first), **tied** (the target shares the top score), **wrong** (another
disease leads) or **no answer** (no disease suggested). Every disease counts
equally within a scenario (case weights).

Ties and missing answers are read directly from the inference result and are
never marked Reliable. Counting them as detected errors would make the checks
look better than they are, so the main figures cover only the cases with a
**single leading disease**:

| Figure | Meaning |
|---|---|
| Correct when Reliable | Share of Reliable results whose answer is correct; to be compared with the share of correct answers without the UQM. |
| Incorrect answers marked Reliable | Number of wrong answers the UQM failed to detect. |
| Correct answers marked Reliable | Share of correct answers accepted as Reliable; low values mean the UQM is overly cautious. |

The notebook also reports the answers behind each status, the same figures per
scenario and the mapping outcome per wording. To show what each check
contributes, the status is decided again without any check, with only the two
ranking checks (C4 and C5), and with each check left out in turn.

## Threshold selection

Among all combinations of the values tried, a setting qualifies if its Reliable
results are correct at least 99% of the time **in every wording**; of these, the
one that marks the most correct answers Reliable is selected. Five-fold
cross-validation over diseases shows whether the selection holds for diseases it
has not seen.

Two decisions are not left to the criterion. Both were made after a first search
on the development part, before the test part was used:

- C4 is fixed at 15%; the criterion alone would set it to 0% and switch it off.
- The thresholds for absent symptoms keep their stricter values, set by judgement.

The thresholds of `uqm-rules-v4` come from run `20261222T205510Z-c0acb3e6`.

In the ordinary cases a denied symptom never rules out the target. **Stress
cases** test that risk separately: the patient truthfully denies a symptom, the
mapping run reads it as a symptom of the target, and the target is excluded. They
are chosen because the mapping fails, so they show whether the UQM notices such
errors, not how often they occur. They are derived when notebook 02 runs and are
not part of `uqm-cases.json`.

## Final result

The rules `uqm-rules-v4` were committed before the test part was evaluated once
(run `20261222T210617Z-7605ff74`). Cases with a single leading disease:

| | Development | Test |
|---|---:|---:|
| Cases (incorrect) | 5,225 (559) | 2,707 (223) |
| Correct without the UQM | 90.79% | 92.34% |
| Correct when Reliable | 99.96% | 99.96% |
| Lowest of the three wordings | 99.82% | 99.81% |
| Incorrect answers marked Reliable (cases) | 2 | 2 |
| Correct answers marked Reliable | 59.4% | 61.1% |

![Main result of the UQM on the test part](../../../docs/assets/images/uqm-main-result.svg)

The figure covers the 2,707 of 3,984 test cases with a single leading disease. The axis in panel a starts at 80%.
Percentages count every disease equally within a scenario, so 2 of 223 incorrect cases appear as 0.3%.

Of all test cases, including ties and cases without an answer, 35.6% are marked
Reliable. No test case was flagged by C3 or C6; see Limitations.

## Cases

Every disease with at least `min_match` symptoms is a target (424 of 864 with
`min_match = 2`; 440 diseases have a single symptom and can never be
suggested). Its symptoms are worded with expressions from the semantic-mapping
dataset, so each case later passes through real mapping decisions.

| Choice | Options |
|---|---|
| Wording | `exact`: ontology label. `natural`: synonym or paraphrase where one exists, otherwise the label. `typo`: a synthetic spelling error. |
| Symptoms given | `full`: all symptoms. `drop_1`: each symptom left out in turn, weight 1 / number of symptoms. |
| Absent symptom | `none`, or `competitor`: the most informative symptom of the closest competing disease that the target does not have (a truthful denial). |

The closest competitor is the best-scoring other disease, given the target's
full symptom list, that has a symptom the target lacks. When a symptom has
several expressions of the chosen kind, one is drawn with a generator seeded by
the case identifier and the symptom.

Targets are split into development (70%) and test (30%) parts with a fixed
seed; diseases with identical symptom lists are kept in the same part. UQM
thresholds are selected on development cases and reported on test cases.

## Configuration `e5-large-baseline`

Mapping decisions come from the saved `e5-large-baseline` run of the
semantic-mapping benchmark: the same model, revision and encoding (no prefix)
as pipeline notebook 02, with its polarity thresholds (present 0.90, absent
0.95). On the seven expressions of the pipeline example case, the run
reproduces the similarities of the first two candidates recorded in the
pipeline trace to six decimals, so the benchmark evaluates the mapping the
pipeline uses.

## Limitations

- Cases are derived from the knowledge graph itself; they are not patient
  records. They test whether the UQM recognises when the system lacks reliable
  information, not clinical correctness.
- Natural wording covers 134 of the 305 symptom concepts linked to diseases;
  other symptoms fall back to the label. Spelling errors are synthetic.
- Absent symptoms are truthful denials and no case contradicts itself, so
  polarity conflicts (C3) and uncertain exclusions (C6) are hardly tested by
  notebook 01. Notebook 02 tests them on stress cases, most of which use a lower
  acceptance threshold for absent symptoms (0.90) than the pipeline (0.95).
- The mapping expressions were already inspected when the mapping thresholds
  were chosen; the mapping dataset's own split is retrospective.
