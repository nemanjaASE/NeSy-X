"""Readable reports for the disease inference benchmark; no metric is recomputed.

Every report states the question it answers, names each scenario and outcome
in plain language, and explains every column. Internal identifiers such as
``drop_1`` or ``no_candidates`` stay in the JSON results only.
"""

from __future__ import annotations

from ...presentation import render_report
from .evaluation import OUTCOMES

EYEBROW = "NeSy-X · Disease inference benchmark"

SCENARIOS = {
    "full": ("All symptoms reported",
             "Every symptom linked to the disease in the knowledge graph. One test case per disease."),
    "drop_1": ("One symptom missing",
               "Each of the disease's symptoms is left out in turn, giving one test case per symptom."),
    "drop_2": ("Two symptoms missing",
               "Each pair of the disease's symptoms is left out in turn, giving one test case per pair "
               "(diseases with three or more symptoms)."),
}
WEIGHTING = ("Every disease counts equally. When a disease has several test cases, each counts as a fraction: "
             "for a disease with four symptoms, each of its four 'one symptom missing' cases counts as a quarter.")

# Outcome -> (name, meaning, category). The category groups the five outcomes
# into the four columns of the summary table.
OUTCOME_TEXT = {
    "correct_unique": ("Correct disease ranked first, alone",
                       "Only the correct disease has the highest score.", "Correct"),
    "indistinguishable_top": ("Correct disease tied for first",
                              "The correct disease shares the highest score with other diseases. "
                              "Their symptom lists match the input equally well, so the system cannot tell them apart.",
                              "Cannot decide"),
    "outranked": ("Another disease ranked higher",
                  "At least one other disease has a strictly higher score than the correct disease.", "Wrong"),
    "not_ranked": ("Correct disease missing from the ranking",
                   "Other diseases are ranked, but the correct disease is not.", "Wrong"),
    "no_candidates": ("No disease suggested",
                      "No disease matches the minimum number of symptoms, so the system gives no answer.",
                      "No answer"),
}
CATEGORIES = {
    "Correct": "The correct disease is the single top-ranked disease.",
    "Cannot decide": "The correct disease is among several diseases with the same top score.",
    "Wrong": "Another disease is ranked above the correct one, or the correct one is not ranked.",
    "No answer": "The input does not match enough symptoms of any disease (insufficient evidence).",
}


def _column(key, label, fmt="text", help=None, **extra):
    column = {"key": key, "label": label, "format": fmt, **extra}
    if fmt == "percent":
        column.setdefault("precision", 1)
    if help:
        column["help"] = help
    return column


def _scenario(name: str) -> str:
    return SCENARIOS.get(name, (name, ""))[0]


def _category_rates(summary: dict) -> dict[str, float]:
    rates = {category: 0.0 for category in CATEGORIES}
    for outcome in OUTCOMES:
        rates[OUTCOME_TEXT[outcome][2]] += summary["outcome_rates"][outcome]
    return rates


# ---------------------------------------------------------------------------


def snapshot_html(manifest: dict) -> str:
    """Describe the frozen test data and the check that benchmark scoring equals the pipeline."""
    stats, parity = manifest["statistics"], manifest["parity"]
    facts = [
        ("Diseases in the knowledge graph", stats["graph_disease_count"], "All Disease nodes in Neo4j."),
        ("Diseases with at least one symptom", stats["diseases_with_symptoms"],
         "Only these diseases can ever be suggested; the others have no symptom links."),
        ("Disease–symptom links", stats["has_symptom_edges"],
         "Number of 'disease has symptom' relations (RO_0002452)."),
        ("Symptom concepts", stats["symptom_nodes"],
         "All Symptom nodes, including obsolete ones and those not linked to any disease."),
        ("Symptoms linked to at least one disease", stats["weighted_symptoms"],
         "Only these symptoms carry a weight and can raise a disease's score. "
         "A symptom mapped to any other concept does not affect the ranking."),
        ("Diseases whose symptom list is identical to another disease", stats["diseases_in_identical_profile_groups"],
         f"Grouped into {stats['identical_profile_groups']:,} sets of identical symptom lists. "
         "Diseases in the same set always receive the same score and can never be told apart."),
    ]
    checks = [
        ("Test cases scored by both implementations", parity["cases"],
         "Every benchmark test case, scored once by the pipeline's Cypher query in Neo4j and once in Python on "
         "this copy."),
        ("Compared fields", len(parity["compared_fields"]),
         "Diseases returned, filter decision, number of matched symptoms, matched symptoms, blocking symptoms and "
         "score. The order of diseases with equal scores is not compared, because the query does not define it."),
        ("Test cases with any difference", parity["mismatched_cases"],
         f"0 means the benchmark measures exactly what the pipeline computes. Scores must agree within "
         f"{parity['score_tolerance']:.0e}, i.e. to about nine decimal places."),
    ]
    rows = lambda items: [{"item": a, "value": b, "meaning": c} for a, b, c in items]
    columns = [_column("item", "Item"), _column("value", "Value", "integer"), _column("meaning", "What it means")]
    return render_report(
        title="Test data: a frozen copy of the knowledge graph", eyebrow=EYEBROW,
        subtitle=(f"Disease–symptom links and symptom weights exported from Neo4j on {manifest['created_at'][:10]}. "
                  "The benchmark reads only this copy, so its results do not change when the database changes."),
        cards=[
            {"label": "Diseases with at least one symptom", "value": stats["diseases_with_symptoms"], "format": "integer"},
            {"label": "Symptoms linked to a disease", "value": stats["weighted_symptoms"], "format": "integer"},
            {"label": "Diseases indistinguishable from another", "value": stats["diseases_in_identical_profile_groups"],
             "format": "integer"},
            {"label": "Differences from pipeline scoring", "value": parity["mismatched_cases"], "format": "integer",
             "tone": "selected"},
        ],
        tables=[
            {"title": "Contents of the copy", "rows": rows(facts), "columns": columns},
            {"title": "Check: the benchmark scores diseases exactly like the pipeline", "rows": rows(checks),
             "columns": columns},
            {"title": "File fingerprints (SHA-256)", "collapsed": True,
             "description": "A changed file produces a different fingerprint, and the benchmark refuses to use it.",
             "rows": [{"item": name, "value": digest} for name, digest in manifest["files"].items()]
                     + [{"item": "Pipeline query (shared/inference/queries/disease-inference.cyp)",
                         "value": manifest["pipeline_query_sha256"]}],
             "columns": [_column("item", "File"), _column("value", "SHA-256")]},
        ],
    )


def ranking_html(results: dict) -> str:
    """Where the correct disease is ranked, in four readable categories and in detail."""
    min_match = results["configuration"]["min_match"]
    scenario_rows, summary_rows, detail_rows = [], [], []
    for name, scenario in results["scenarios"].items():
        label, description = SCENARIOS.get(name, (name, ""))
        summary = scenario["summary"]
        scenario_rows.append({"scenario": label, "input": description,
                              "diseases": summary["diseases"], "cases": summary["cases"]})
        summary_rows.append({"scenario": label, "diseases": summary["diseases"], **_category_rates(summary)})
    for outcome in OUTCOMES:
        name, meaning, category = OUTCOME_TEXT[outcome]
        row = {"outcome": name, "meaning": meaning, "category": category}
        for scenario_name, scenario in results["scenarios"].items():
            row[scenario_name] = scenario["summary"]["outcome_rates"][outcome]
        detail_rows.append(row)
    return render_report(
        title="Does the correct disease come first?", eyebrow=EYEBROW,
        subtitle=("Each disease's own symptoms are given to the system as input, and we check where that disease "
                  "appears in the ranking. Diseases are ranked by the sum of their matched symptom weights, "
                  "adjusted for the number of symptoms each disease has."),
        tables=[
            {"title": "Test scenarios", "rows": scenario_rows, "description": WEIGHTING,
             "columns": [_column("scenario", "Scenario"), _column("input", "Input given to the system"),
                         _column("diseases", "Diseases", "integer",
                                 help=f"Diseases with at least {min_match} symptoms (the minimum needed to rank)."),
                         _column("cases", "Test cases", "integer")]},
            {"title": "Summary: what happened in each test case", "rows": summary_rows,
             "description": "Each row adds up to 100%. Every disease counts equally.",
             "columns": [_column("scenario", "Scenario"), _column("diseases", "Diseases", "integer"),
                         *[_column(c, c, "percent", help=text) for c, text in CATEGORIES.items()]]},
            {"title": "Category definitions", "rows": [{"category": c, "meaning": t} for c, t in CATEGORIES.items()],
             "columns": [_column("category", "Category"), _column("meaning", "Meaning")]},
            {"title": "Detailed outcomes", "rows": detail_rows,
             "description": "The five detailed outcomes behind the summary categories, per scenario.",
             "columns": [_column("outcome", "Outcome"), _column("meaning", "What it means"),
                         _column("category", "Summary category"),
                         *[_column(n, _scenario(n), "percent") for n in results["scenarios"]]]},
        ],
        notes=[
            f"'No answer' follows from the rule that a disease needs at least {min_match} matching symptoms to be "
            "ranked. It is a deliberate abstention, not a ranking error.",
            "The test cases come from the knowledge graph itself; they measure the ranking rule under complete or "
            "reduced input, not clinical diagnostic accuracy.",
        ],
    )


def _position(case: dict) -> str:
    if case["rank_best"] is None:
        return "Not ranked (no disease suggested)"
    if case["rank_best"] == case["rank_worst"]:
        return f"{case['rank_best']}"
    return f"{case['rank_best']}–{case['rank_worst']} (tied with {case['tie_size'] - 1} other diseases)"


def _counted(case: dict, k: int) -> str:
    if case["rank_best"] is None or case["rank_best"] > k:
        return "No"
    return "Yes, certainly" if case["rank_worst"] <= k else "Maybe"


def _examples(results: dict, ks: list[int]) -> list[dict]:
    """Pick real test cases that show each way a case can be counted."""
    wanted = [
        ("full", lambda c: c["outcome"] == "correct_unique"),
        ("full", lambda c: c["outcome"] == "indistinguishable_top"),
        (None, lambda c: c["rank_best"] is not None and c["rank_best"] > 1
         and any(c["rank_best"] <= k < c["rank_worst"] for k in ks)),
        (None, lambda c: c["outcome"] == "no_candidates"),
    ]
    rows = []
    for scenario_name, condition in wanted:
        names = [scenario_name] if scenario_name else list(results["scenarios"])
        for name in names:
            if name not in results["scenarios"]:
                continue
            cases = sorted((c for c in results["scenarios"][name]["cases"] if condition(c)),
                           key=lambda c: (len(c["present"]), c["target_label"], c["id"]))
            if cases:
                case = cases[0]
                row = {"disease": case["target_label"], "scenario": _scenario(name), "position": _position(case)}
                row.update({f"top{k}": _counted(case, k) for k in ks})
                rows.append(row)
                break
    return rows


def _answers(hit: dict) -> dict[str, float]:
    """Split Top-k into three shares that add up to 100%."""
    certain, possible = hit["pessimistic_rate"], hit["optimistic_rate"]
    return {"yes": certain, "maybe": possible - certain, "no": 1 - possible}


def _topk_title(k: int) -> str:
    return ("Top-1: is the correct disease the first suggestion?" if k == 1
            else f"Top-{k}: is the correct disease among the first {k} suggestions?")


def topk_html(results: dict) -> str:
    """Top-k accuracy as three answers per test case, with definitions, an illustration and real examples."""
    ks = [int(k) for k in next(iter(results["scenarios"].values()))["summary"]["hits"]]
    terms = [
        ("Top-k", "Is the correct disease among the first k diseases the system suggests? "
                  "Top-1 means first place; Top-3 means one of the first three; Top-5 one of the first five."),
        ("Tied diseases", "Two or more diseases with exactly the same score. The system cannot say which of them "
                          "should come first, so their order is arbitrary."),
        ("Yes, certainly", "The correct disease is among the first k, whatever the order of the tied diseases."),
        ("Maybe", "The correct disease is among the first k only for some orders of the tied diseases. "
                  "The answer depends only on the arbitrary order of diseases with the same score."),
        ("No", "The correct disease is not among the first k in any order, or no disease is suggested at all."),
    ]
    illustration = [
        {"position": "1", "disease": "Disease A", "score": 9.0, "note": ""},
        {"position": "2–4", "disease": "Disease B", "score": 7.6, "note": "tied"},
        {"position": "2–4", "disease": "Disease C", "score": 7.6, "note": "tied · the correct disease"},
        {"position": "2–4", "disease": "Disease D", "score": 7.6, "note": "tied"},
        {"position": "5", "disease": "Disease E", "score": 5.0, "note": ""},
    ]
    answer_columns = [
        _column("yes", "Yes, certainly", "percent", help="Among the first k whatever the order of tied diseases."),
        _column("maybe", "Maybe", "percent", help="Among the first k only for some orders of tied diseases."),
        _column("no", "No", "percent", help="Not among the first k, or no disease suggested."),
    ]
    result_tables = []
    for k in ks:
        rows = [{"scenario": _scenario(name), "diseases": scenario["summary"]["diseases"],
                 **_answers(scenario["summary"]["hits"][str(k)])}
                for name, scenario in results["scenarios"].items()]
        description = "Each row adds up to 100%. Every disease counts equally."
        if k == 1:
            description += (" These are the categories of the previous report in other words: 'Yes, certainly' = "
                            "Correct, 'Maybe' = Cannot decide, 'No' = Wrong + No answer.")
        result_tables.append({"title": _topk_title(k), "rows": rows, "description": description,
                              "columns": [_column("scenario", "Scenario"), _column("diseases", "Diseases", "integer"),
                                          *answer_columns]})
    return render_report(
        title="Is the correct disease among the first k suggestions?", eyebrow=EYEBROW,
        subtitle=("A clinician usually reviews several suggestions, not only the first. Top-k asks whether the "
                  "correct disease is among the first k (k = " + ", ".join(map(str, ks)) + "). Diseases with the "
                  "same score have no defined order, so each test case gets one of three answers: "
                  "Yes, certainly · Maybe · No."),
        tables=[
            {"title": "Terms", "rows": [{"term": t, "meaning": m} for t, m in terms],
             "columns": [_column("term", "Term"), _column("meaning", "Meaning")]},
            {"title": "Illustration (invented ranking)", "rows": illustration,
             "description": ("Disease C is correct. B, C and D have the same score, so C can be 2nd, 3rd or 4th. "
                             "Top-1: No (A is always first). Top-3: Maybe (C is in the first three only if it is "
                             "placed before B or D). Top-5: Yes, certainly (C is at worst 4th)."),
             "columns": [_column("position", "Position"), _column("disease", "Disease"),
                         _column("score", "Score", "decimal", precision=1), _column("note", "Note")]},
            *result_tables,
            {"title": "Examples from the test data", "rows": _examples(results, ks),
             "description": ("How individual test cases are answered. Position is the place of the correct disease "
                             "in the ranking; a range such as 1–32 means it shares its score with other diseases "
                             "and could be anywhere in that range."),
             "columns": [_column("disease", "Correct disease"), _column("scenario", "Scenario"),
                         _column("position", "Position in the ranking"),
                         *[_column(f"top{k}", f"Top-{k}") for k in ks]]},
        ],
        notes=["'Yes, certainly' is what the system achieves with the reported symptoms. 'Maybe' is uncertainty "
               "caused only by diseases with identical scores; a better tie-breaker could move it to 'Yes' or 'No'."],
    )


def exclusion_html(results: dict) -> str:
    """Whether a symptom reported as absent rules out the diseases that have it."""
    summary = results["exclusion"]["summary"]
    rows = [
        {"item": "Test cases", "value": f"{summary['cases']:,}",
         "meaning": "Each case gives all symptoms of a disease plus one symptom reported as absent."},
        {"item": "Similar disease correctly ruled out", "value": f"{summary['exclusion_rate']:.1%}",
         "meaning": "The absent symptom belongs to a similar disease; that disease must be marked as excluded."},
        {"item": "Correct disease kept", "value": f"{summary['survival_rate']:.1%}",
         "meaning": "The absent symptom is not in the correct disease's list, so it must remain in the ranking."},
    ]
    return render_report(
        title="Does an absent symptom rule out the right diseases?", eyebrow=EYEBROW,
        subtitle=("When a patient reports that a symptom is absent, every disease that has this symptom is excluded "
                  "from the ranking. This test checks that rule."),
        tables=[{"title": "Absent-symptom filter", "rows": rows,
                 "columns": [_column("item", "Item"), _column("value", "Value"), _column("meaning", "What it means")]}],
        notes=["The absent symptom is chosen so that the correct disease does not have it, which makes success "
               "certain by design. The test confirms the filter logic; it does not measure what happens when an "
               "absent symptom is wrong or uncertain."],
    )


def results_markdown(results: dict) -> str:
    """Markdown summary saved next to the result JSON, using the same wording as the HTML reports."""
    ks = results["configuration"]["hit_ks"]
    lines = ["# Disease inference benchmark", "",
             f"Configuration `{results['config_name']}` · run `{results['run_id']}` · "
             f"data fingerprint `{results['snapshot_sha256'][:12]}`", "",
             "## What happened in each test case", "", WEIGHTING, "",
             "| Scenario | Diseases | Test cases | " + " | ".join(CATEGORIES) + " |",
             "|---|---:|---:|" + "---:|" * len(CATEGORIES)]
    for name, scenario in results["scenarios"].items():
        s = scenario["summary"]
        lines.append(f"| {_scenario(name)} | {s['diseases']} | {s['cases']} | "
                     + " | ".join(f"{v:.1%}" for v in _category_rates(s).values()) + " |")
    lines += ["", *[f"- **{c}:** {t}" for c, t in CATEGORIES.items()], "",
              "## Top-k: is the correct disease among the first k suggestions?", "",
              "Diseases with the same score have no defined order, so each test case is answered 'Yes, certainly', "
              "'Maybe' (depends only on the order of tied diseases) or 'No'. Each row adds up to 100%.", "",
              "| Scenario | Top-k | Yes, certainly | Maybe | No |", "|---|---|---:|---:|---:|"]
    for name, scenario in results["scenarios"].items():
        for k in ks:
            answers = _answers(scenario["summary"]["hits"][str(k)])
            lines.append(f"| {_scenario(name)} | Top-{k} | {answers['yes']:.1%} | {answers['maybe']:.1%} | "
                         f"{answers['no']:.1%} |")
    summary = results["exclusion"]["summary"]
    lines += ["", "## Absent-symptom filter", "",
              f"{summary['cases']} test cases: similar disease ruled out in {summary['exclusion_rate']:.1%}, "
              f"correct disease kept in {summary['survival_rate']:.1%}.", "", "## Notes", ""]
    lines += [f"- {note}" for note in results["notes"]]
    return "\n".join(lines) + "\n"
