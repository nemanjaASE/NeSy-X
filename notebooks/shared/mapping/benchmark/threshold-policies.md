# Cost-sensitive threshold selection for semantic mapping

**English** | [Srpski](threshold-policies.sr.md)

## Research question and scope

Can abstention reduce wrong automatic ontology mappings, and how much mapping
coverage is lost? `02-threshold-selection.ipynb` evaluates this trade-off using
the existing frozen dataset and split. It does not change the pipeline policy.

This is **retrospective, exploratory evaluation**: annotations, earlier results,
and candidate cost settings have already been inspected. The references measure
URI agreement, not clinical correctness. The split groups shared reference URIs
and identical normalized inputs; broader semantic families are not independently
adjudicated. EXACT and pending references remain controls, outside selection.

## Retrieval evidence

The benchmark calls the same `map_findings` implementation as pipeline notebook
02. It retains five distinct URI candidates by default; optional `top_k` in a
model configuration changes this number. Scores are cosine similarities. Equal
scores retain loaded catalogue order (the benchmark loads the catalogue by URI).

`mapping_margin = top1_similarity - top2_similarity`. It is `null` when fewer
than two candidates are retained. Candidates remain available after abstention.
Neither margin nor lower-ranked candidates affect the top-1 acceptance rule.

Recall@1/3/5 asks whether the single reference URI is among the first k
candidates, independently of the acceptance threshold. Only scored mapping
references enter its denominator. With fewer than k catalogue concepts, use
the full catalogue. With insufficient stored candidates, the case is unscored
at that k; missing evidence is reported, never counted as a retrieval failure.
Recall@1 consequently equals top-1 accuracy when their eligible cases agree.

The expression dataset has no present/absent annotation. Its scalar cutoff
applies to all expressions; polarity-specific safety requires a separate dataset.

## Three outcomes and their denominators

| Outcome | Mapping reference | NO_MATCH reference |
|---|---|---|
| CA | Correct URI accepted | Not applicable |
| WA | Wrong URI accepted | Any URI accepted |
| AB | Abstained | Correct rejection |

For each evaluated group, `N = CA + WA + AB`:

- Coverage = `(CA + WA) / N`.
- Accepted precision = `CA / (CA + WA)`.
- Selective risk = `WA / (CA + WA)`.
- Correct mapping recall = `CA / N` for mapping references.
- NO_MATCH false acceptance = `WA / N` for rejection references.

Precision and risk are undefined when nothing is accepted. NO_MATCH precision
is not a useful performance goal: all its accepted predictions are errors.
Top-1 accuracy ignores the threshold. CA/WA/AB supplement rather than replace
these metrics. Pooled metrics count every eligible expression equally and are
dominated by large groups; group tables must accompany them.

## Primary criterion: macro utility

For mapping groups: `U_g(c, tau) = (CA_g - c * WA_g) / N_g`.
For NO_MATCH: `U_NO_MATCH(c, tau) = (AB_g - c * WA_g) / N_g`.

The selected threshold maximizes the arithmetic mean of these four group
utilities on **development only**. Every group has weight 1/4 regardless of size.
Ties prefer higher pooled accepted precision, then a higher threshold. An
undefined precision ranks below a defined precision.

The primary experimental assumption is `c=2`; sensitivity settings are
`c in {0,1,2,4,9}`. These are not clinically established harm values. Keep and
report all settings rather than selecting the most attractive test result.
At `c=0`, utilities and tie rules exactly reproduce the legacy selector.

Acceptance uses `score >= tau`. Candidate thresholds are -1, 1 and the next
representable float above each development score, when within [-1,1]. This is
the existing selector's threshold family. It cannot abstain from a score exactly
1 with a cutoff restricted to this interval. Full precision is saved; display
rounding never affects decisions.

All selected policies, including the fixed configuration cutoff, are evaluated
on the **same development and retrospective test partitions**. The test outcomes
do not enter the selection algorithm. Full-dataset fixed results cannot be
compared directly with test-only cost-sensitive threshold selection results without matching the partition.

For a hypothetical calibrated mapping probability p and rewards +1/0/-c,
acceptance has positive expected utility if `p > c/(1+c)`. Cosine and margin are
not such probabilities. A cost of 9 therefore does not guarantee 90% precision,
and optimizing a group average does not establish an individual confidence level.

## Secondary empirical constraint policy

Choose the candidate threshold with maximum pooled development coverage subject
to **each** mapping group's accepted precision >= 0.95, NO_MATCH false acceptance
<= 0.05, and at least 20 accepted references in **each** mapping group.
Ties prefer pooled precision and then the higher threshold.

All three settings are explicit experimental assumptions in `THRESHOLD_OPTIONS`, not
inferred clinical requirements. Minimum support prevents a policy based on one
accepted example from satisfying the condition. It does not provide a confidence
interval. If no threshold satisfies every condition, report `infeasible` and
apply no fallback. These are empirical development constraints, not guaranteed
test performance or a statement that the system is “95% sure”.

## Risk–coverage curves and AURC

Cosine and margin are evaluated separately as confidence orderings; larger
values enter first. All equal-score cases enter together. With cumulative
coverage C_i and risk R_i after tie block i, the descriptive area is
`AURC = sum_i (C_i - C_(i-1)) * R_i`, a right-endpoint step sum.
Risk at zero coverage is undefined; it is not plotted as a measured zero error.

Report SYNONYM, PARAPHRASE and TYPO separately. The explicitly pooled
ALL_NON_EXACT curve also counts accepted NO_MATCH cases as errors. A separate
NO_MATCH AURC is omitted because its risk is always one whenever it accepts.
Missing margins are excluded and their counts reported. Compare signals on the
same eligible cases. AURC summarizes score ordering; it is not calibrated
uncertainty, clinical validation or a sufficient standalone model ranking.

## Running and saved evidence

1. Run notebook 01 with the selected model configuration and save its result.
2. Open notebook 02 in a fresh kernel. Set `CONFIG_NAME` and optionally `RUN_ID`.
3. Record `THRESHOLD_OPTIONS`; load and validate the saved predictions and split.
4. Inspect policy/group tables, development diagnostics, AURC and risk–coverage curves.
5. Export the analyses beneath the source run. No model inference is repeated.

Source schema 3.1 retains `candidates`, `mapping_margin`, `applied_threshold`,
`decision`, `decision_reason`, `outcome`, and `reference_rank_within_top_k` per case.
It records manual fixed-policy provenance, model/encoding settings and exact
file fingerprints plus canonical catalogue and ordered embedding-index hashes.
Different hash types identify different objects; they are not interchangeable.

`threshold-policies/<export_id>/` stores JSON, Markdown, HTML, PNG and SVG. The JSON
records parameters, source-file hash, split hash, development curve, selected
policies, outcomes and risk–coverage data. The source run and pipeline cutoff
are not overwritten. Existing schema 3.0 runs remain readable: top-1 scores
support cost-sensitive threshold selection, but candidate/margin evaluation requires a fresh inference run.
Notebook 02 owns all threshold-policy selection and diagnostics. Notebook 03 reads these policy exports and compares one chosen policy under identical assumptions across configurations. It never retunes thresholds.

Offline software checks, from the notebooks directory:

```powershell
.\.venv\Scripts\python.exe -B -m unittest shared.tests.mapping.test_benchmark shared.tests.mapping.test_matching_and_trace -v
```

## Methodological references

- [Franc, Prusa and Voracek (2023), Optimal Strategies for Reject Option Classifiers](https://www.jmlr.org/papers/v24/21-0048.html): cost-based and constrained reject-option formulations. This implementation evaluates empirical heuristic scores, without claiming the paper's optimality conditions hold.
- [Geifman and El-Yaniv (2017), Selective Classification for Deep Neural Networks](https://papers.nips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html): selective risk and coverage. Its statistical risk-control procedure is not implemented here.
- [Traub et al. (2024), Overcoming Common Flaws in the Evaluation of Selective Classification Systems](https://arxiv.org/abs/2407.01032): limitations of common evaluation metrics. AURC is supplementary here; the paper's AUGRC is not implemented.

The contribution to evaluate is the integration and measured behaviour of
ontology mapping with abstention and traceable evidence. The underlying
reject-option, margin, Recall@k and risk–coverage concepts are established methods.

The notebook renders summary cards, policy tables, group outcomes and both AURC
figures inside one HTML report. Development and test remain clearly labelled;
the development AURC section can be expanded. The analysis is computed once.
