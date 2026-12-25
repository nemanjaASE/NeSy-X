"""Reports for the UQM benchmark notebooks, in the shared notebook report style."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from ...presentation import render_report
from ..report import check_label

EYEBROW = "NeSy-X · UQM benchmark 00"
WORDING_TEXT = {
    "exact": "Ontology label",
    "natural": "Synonym or paraphrase where available, otherwise the label",
    "typo": "Synthetic spelling error",
}
COMPLETENESS_TEXT = {"full": "All symptoms", "drop_1": "One symptom missing (each in turn)"}
ABSENT_TEXT = {"none": "None", "competitor": "One symptom of the closest competitor"}


def _column(key: str, label: str, fmt: str = "text", **extra) -> dict:
    return {"key": key, "label": label, "format": fmt, **extra}


def sources_html(snapshot_manifest: dict, mapping_digest: str, mapping_expressions: int) -> str:
    """Which frozen inputs the cases are built from, with their fingerprints."""
    snapshot_file, snapshot_digest = next(iter(snapshot_manifest["files"].items()))
    rows = [
        {"source": "Disease-symptom snapshot", "file": snapshot_file, "fingerprint": snapshot_digest,
         "use": "Target diseases, their symptoms, IC weights and competitors."},
        {"source": "Semantic-mapping dataset", "file": "symptom-full-test.json", "fingerprint": mapping_digest,
         "use": "Expressions for each symptom: label, synonym or paraphrase, spelling error."},
    ]
    return render_report(eyebrow=EYEBROW, title="Which data are the cases built from?", cards=[
        {"label": "Diseases in the snapshot", "value": snapshot_manifest["statistics"]["diseases_with_symptoms"],
         "format": "integer"},
        {"label": "Mapping expressions", "value": mapping_expressions, "format": "integer"},
    ], tables=[{"title": "Sources", "rows": rows, "columns": [
        _column("source", "Source"), _column("file", "File"), _column("use", "What is taken from it"),
        _column("fingerprint", "SHA-256")]}],
        notes=["Both files are frozen; their fingerprints are recorded in the case manifest."])


def coverage_html(summary: dict) -> str:
    """Whether the configured mapping run contains a result for every expression the cases use."""
    return render_report(eyebrow=EYEBROW, title="Can the configured mapping run evaluate these cases?", cards=[
        {"label": "Mapping configuration", "value": summary["config_name"]},
        {"label": "Run", "value": summary["run_id"]},
        {"label": "Expressions used by the cases", "value": summary["expressions_used"], "format": "integer",
         "tone": "selected"},
    ], tables=[], notes=[
        f"Every expression has a result in this run (model {summary['model']}, "
        f"{summary['ontology_count']} candidate concepts). The cases themselves do not depend on the model.",
    ])


def split_html(snapshot: dict, targets: list[dict], split: dict[str, str], *, min_match: int) -> str:
    """How many diseases can be targets, and how they are split."""
    parts = Counter(split.values())
    return render_report(eyebrow=EYEBROW, title="Which diseases are targets, and how are they split?", cards=[
        {"label": "Diseases with symptoms", "value": len(snapshot["diseases"]), "format": "integer"},
        {"label": f"Fewer than {min_match} symptoms (cannot be ranked)",
         "value": len(snapshot["diseases"]) - len(targets), "format": "integer"},
        {"label": "Target diseases", "value": len(targets), "format": "integer", "tone": "selected"},
        {"label": "Development", "value": parts.get("development", 0), "format": "integer"},
        {"label": "Test", "value": parts.get("test", 0), "format": "integer"},
    ], tables=[], notes=[
        "A disease with fewer symptoms than MIN_MATCH can never be suggested, so it cannot be a target.",
        "Diseases with identical symptom lists are always placed in the same part.",
    ])


def cases_html(built: dict, statistics: dict) -> str:
    """Cases per scenario and split, how natural wording was obtained, and one example."""
    counts = Counter((c["wording"], c["completeness"], c["absent_variant"], c["split"]) for c in built["cases"])
    rows = []
    for wording in WORDING_TEXT:
        for completeness in COMPLETENESS_TEXT:
            for absent in ABSENT_TEXT:
                rows.append({"wording": WORDING_TEXT[wording], "completeness": COMPLETENESS_TEXT[completeness],
                             "absent": ABSENT_TEXT[absent],
                             "development": counts[(wording, completeness, absent, "development")],
                             "test": counts[(wording, completeness, absent, "test")]})
    natural = statistics["natural_expressions"]
    example_cases = [c for c in built["cases"] if c["completeness"] == "full" and c["absent_variant"] == "competitor"]
    target = example_cases[0]["target_uri"] if example_cases else None
    examples = [{"wording": WORDING_TEXT[c["wording"]],
                 "present": "; ".join(f"{e['text']} → {e['label']}" for e in c["present"]),
                 "absent": "; ".join(f"{e['text']} → {e['label']}" for e in c["absent"]) or "—"}
                for c in example_cases if c["target_uri"] == target]
    tables = [
        {"title": "Cases per scenario", "rows": rows, "columns": [
            _column("wording", "How symptoms are worded"), _column("completeness", "Symptoms given"),
            _column("absent", "Absent symptom"), _column("development", "Development", "integer"),
            _column("test", "Test", "integer")]},
        {"title": "Where the natural wording comes from", "rows": [
            {"source": "Synonym or paraphrase", "expressions": natural["from_synonym_or_paraphrase"]},
            {"source": "Ontology label (no synonym or paraphrase available)", "expressions": natural["fallback_to_label"]},
        ], "columns": [_column("source", "Source"), _column("expressions", "Expressions", "integer")]},
    ]
    if examples:
        tables.append({"title": f"Example: {example_cases[0]['target_label']} (all symptoms, one absent)",
                       "rows": examples, "columns": [
                           _column("wording", "Wording"), _column("present", "Reported present (text → reference)"),
                           _column("absent", "Reported absent (text → reference)")]})
    return render_report(eyebrow=EYEBROW, title="Which test cases were built?", cards=[
        {"label": "Cases", "value": statistics["cases"], "format": "integer", "tone": "selected"},
        {"label": "Development", "value": statistics["cases_by_split"].get("development", 0), "format": "integer"},
        {"label": "Test", "value": statistics["cases_by_split"].get("test", 0), "format": "integer"},
    ], tables=tables, notes=[
        "The reference is the concept the expression was written for; the mapping model may read it differently.",
        "A case with one symptom missing has weight 1 / number of symptoms, so every disease counts equally.",
        f"{statistics['diseases_without_competitor']} target diseases have no competitor with a symptom they lack; "
        "they have no case with an absent symptom.",
    ])


def saved_html(manifest_path: Path, manifest: dict) -> str:
    """Where the cases and their manifest were saved."""
    folder = manifest_path.parent
    rows = [{"file": name, "path": str(folder / name), "fingerprint": digest}
            for name, digest in manifest["files"].items()]
    rows.append({"file": manifest_path.name, "path": str(manifest_path), "fingerprint": "—"})
    return render_report(eyebrow=EYEBROW, title="Which files were saved?", tables=[
        {"title": "Saved files", "rows": rows, "columns": [
            _column("file", "File"), _column("path", "Saved location"), _column("fingerprint", "SHA-256")]},
    ], notes=["Saving refuses to replace existing cases unless OVERWRITE is set."])


# ---------------------------------------------------------------------------
# Notebook 01: evaluation

EVAL_EYEBROW = "NeSy-X · UQM benchmark 01"
ANSWER_TEXT = {
    "correct": "Correct disease alone first",
    "tied": "Correct disease tied first",
    "wrong": "Another disease first",
    "no_answer": "No disease suggested",
}
STATUS_TEXT = {"reliable": "Reliable", "uncertain": "Uncertain", "cannot_distinguish": "Cannot distinguish",
               "insufficient_evidence": "Insufficient evidence"}


WORDING_SHORT = {"exact": "Label", "natural": "Synonym or paraphrase", "typo": "Spelling error"}
COMPLETENESS_SHORT = {"full": "All", "drop_1": "One missing"}
ABSENT_SHORT = {"none": "None", "competitor": "Competitor's"}


def _percent(key: str, label: str, precision: int = 1, **extra) -> dict:
    return _column(key, label, "percent", precision=precision, **extra)


def evaluation_inputs_html(config: dict, manifest: dict, policy: dict, *, split: str, cases: int,
                           diseases: int) -> str:
    """Which cases, mapping run and UQM rules are evaluated."""
    rows = [
        {"item": "Cases", "value": f"{manifest['dataset_version']} ({manifest['files']['uqm-cases.json'][:12]}…)"},
        {"item": "Mapping run", "value": f"{config['mapping_config']} / {config['mapping_run']}"},
        {"item": "Mapping thresholds",
         "value": f"present {config['mapping_thresholds']['present']}, absent {config['mapping_thresholds']['absent']}"},
        {"item": "UQM rules", "value": f"{policy['version']} ({policy.get('status') or '—'})"},
    ]
    return render_report(eyebrow=EVAL_EYEBROW, title="What is evaluated?", cards=[
        {"label": "Part evaluated", "value": split, "tone": "selected"},
        {"label": "Cases", "value": cases, "format": "integer"},
        {"label": "Target diseases", "value": diseases, "format": "integer"},
    ], tables=[{"title": "Inputs", "rows": rows, "columns": [_column("item", "Input"), _column("value", "Value")]}],
        notes=["Only one part is evaluated per run. The test part stays unseen until the UQM thresholds are final."])


def mapping_html(summary: dict) -> str:
    """How often the mapping abstained or misread an expression, per wording."""
    rows = [{"wording": WORDING_TEXT[r["wording"]], "expressions": r["expressions"], "abstained": r["abstained"],
             "misread": r["misread"]} for r in summary["mapping"]]
    return render_report(eyebrow=EVAL_EYEBROW, title="How often was a symptom not recognised or misread?", tables=[
        {"title": "Mapping outcome per wording", "rows": rows, "columns": [
            _column("wording", "How symptoms are worded"), _column("expressions", "Expressions", "integer"),
            _percent("abstained", "Not recognised"), _percent("misread", "Read as another concept")]},
    ], notes=["Counts are per expression, not weighted by disease. 'Read as another concept' means the mapping "
              "accepted a concept other than the one the expression was written for."])


def _separation_columns() -> list[dict]:
    return [_percent("correct", "Correct"), _percent("reliable_share", "Marked Reliable"),
            _percent("correct_when_reliable", "Correct when Reliable", precision=2),
            _percent("correct_kept_reliable", "Correct answers marked Reliable")]


def status_html(summary: dict) -> str:
    """The headline: what lies behind each status, and how well Reliable separates single leading diseases."""
    leader = summary["single_leader"]
    rows = [{"status": STATUS_TEXT[r["status"]], "share": r["share"],
             **{answer: r[answer] for answer in ANSWER_TEXT}} for r in summary["statuses"]]
    return render_report(eyebrow=EVAL_EYEBROW, title="Does the status separate correct from incorrect answers?",
                         cards=[
        {"label": "Cases with a single leading disease", "value": leader["share"], "format": "percent", "precision": 1},
        {"label": "Correct among them", "value": leader["correct"], "format": "percent", "precision": 1},
        {"label": "Marked Reliable", "value": leader["reliable_share"], "format": "percent", "precision": 1},
        {"label": "Correct when Reliable", "value": leader["correct_when_reliable"], "format": "percent",
         "precision": 2, "tone": "selected"},
        {"label": "Incorrect answers marked Reliable",
         "value": f"{leader['incorrect_reliable_cases']} of {leader['incorrect_cases']} cases"},
        {"label": "Correct answers marked Reliable", "value": leader["correct_kept_reliable"], "format": "percent",
         "precision": 1},
    ], tables=[{"title": "Answers behind each status (all cases)", "rows": rows, "columns": [
        _column("status", "Status"), _percent("share", "Share of cases"),
        *[_percent(answer, text) for answer, text in ANSWER_TEXT.items()]]}],
        notes=["The cards cover only cases with a single leading disease. Ties and missing answers are never marked "
               "Reliable by construction, so including them would make the UQM look better than its checks are.",
               "Each table row adds up to 100% after the share of cases. Every disease counts equally within a "
               "scenario (case weights); case counts are not weighted."])


def scenarios_html(summary: dict) -> str:
    """The separation for every combination of wording, completeness and absent symptom."""
    rows = [{**r, "wording": WORDING_SHORT[r["wording"]], "completeness": COMPLETENESS_SHORT[r["completeness"]],
             "absent": ABSENT_SHORT[r["absent_variant"]]} for r in summary["scenarios"]]
    return render_report(eyebrow=EVAL_EYEBROW, title="How does the result depend on the scenario?", tables=[
        {"title": "Scenarios", "rows": rows, "columns": [
            _column("wording", "Wording"), _column("completeness", "Symptoms given"),
            _column("absent", "Absent symptom"), _column("diseases", "Diseases", "integer"),
            _percent("single_leader_share", "Single leading disease"), *_separation_columns()]},
    ], notes=["The last four columns cover only the cases with a single leading disease."])


def checks_benchmark_html(summary: dict) -> str:
    """How often each check flags, and what the status would be worth without it."""
    checks = [{**r, "check": check_label(r["check"])} for r in summary["checks"]]
    variants = [{**r, "variant": _variant_text(r), "accepted": r["incorrect_reliable_cases"],
                 "full": r["variant"] == "all"} for r in summary["contributions"]]
    return render_report(eyebrow=EVAL_EYEBROW, title="Which checks does the status depend on?", tables=[
        {"title": "How often each check flags", "rows": checks, "columns": [
            _column("check", "Check", nowrap=True), _column("flagged_cases", "Flagged cases", "integer"),
            _percent("flagged_share", "Flagged"), _percent("correct_when_flagged", "Correct when flagged"),
            _percent("correct_when_passed", "Correct when passed")]},
        {"title": "What does each check contribute?", "rows": variants, "highlight_key": "full",
         "description": "The status decided again with only some of the checks.", "columns": [
             _column("variant", "Checks used"), _percent("reliable_share", "Marked Reliable"),
             _percent("correct_when_reliable", "Correct when Reliable", precision=2),
             _column("accepted", "Incorrect answers marked Reliable (cases)", "integer"),
             _percent("correct_kept_reliable", "Correct answers marked Reliable")]},
    ], notes=["Both tables cover only the cases with a single leading disease.",
              "A check matters if removing it lets more incorrect answers through. If removing it changes nothing, "
              "these cases give no evidence for it; it may still matter for inputs they do not contain.",
              "C7 adds only Low reasons, so it never changes the status."])


def _variant_text(row: dict) -> str:
    if row["variant"] == "without":
        return f"Without {check_label(row['check'])}"
    return {"all": "All seven checks", "none": "No checks (every single leading disease accepted)",
            "ranking_only": "Only C4 Lead and C5 Evidence amount"}[row["variant"]]


def results_saved_html(path: Path) -> str:
    """Where the run was saved."""
    return render_report(eyebrow=EVAL_EYEBROW, title="Where was the run saved?", tables=[
        {"title": "Saved files", "rows": [
            {"file": path.name, "content": "Provenance, summaries and a compact record of every case",
             "path": str(path)},
            {"file": "results.md", "content": "The summaries as Markdown", "path": str(path.parent / "results.md")}],
         "columns": [_column("file", "File"), _column("content", "Content"), _column("path", "Saved location")]},
    ], notes=["The JSON file is large and is not stored in git; run this notebook again to regenerate it."])


def results_markdown(results: dict) -> str:
    """The summaries as Markdown, saved next to the result JSON."""
    summary, config, policy = results["summary"], results["config"], results["policy"]
    leader = summary["single_leader"]

    def share(value: float | None, digits: int = 1) -> str:
        return "—" if value is None else f"{value:.{digits}%}"

    def table(headings: list[str], rows: list[list], text_columns: int = 1) -> list[str]:
        align = "|" + "---|" * text_columns + "---:|" * (len(headings) - text_columns)
        return ["| " + " | ".join(headings) + " |", align, *["| " + " | ".join(map(str, r)) + " |" for r in rows], ""]

    def quality(row: dict) -> list[str]:
        return [share(row["correct"]), share(row["reliable_share"]), share(row["correct_when_reliable"], 2),
                share(row["correct_kept_reliable"])]

    limits = ", ".join(f"{name} {value}" for name, value in policy["thresholds"].items())
    lines = [
        "# UQM benchmark", "",
        f"Configuration `{config['name']}` · run `{results['run_id']}` · part `{results['split']}` · rules "
        f"`{policy['version']}` ({policy['status']})", "",
        f"Thresholds: {limits}. Mapping run `{config['mapping_config']}/{config['mapping_run']}`; cases fingerprint "
        f"`{results['cases']['files']['uqm-cases.json'][:12]}`.", "",
        "Every disease counts equally within a scenario; case counts are not weighted.", "",
        "## Answers behind each status (all cases)", "",
        *table(["Status", "Share of cases", *ANSWER_TEXT.values()],
               [[STATUS_TEXT[r["status"]], share(r["share"]), *[share(r[a]) for a in ANSWER_TEXT]]
                for r in summary["statuses"]]),
        "## Cases with a single leading disease", "",
        "Ties and missing answers are never marked Reliable by construction, so the figures below cover only the "
        f"cases in which one disease leads alone ({share(leader['share'])} of all cases).", "",
        *table(["Correct", "Marked Reliable", "Correct when Reliable", "Correct answers marked Reliable",
                "Incorrect answers marked Reliable"],
               [[*quality(leader), f"{leader['incorrect_reliable_cases']} of {leader['incorrect_cases']} cases"]],
               text_columns=0),
        "### Scenarios", "",
        *table(["Wording", "Symptoms given", "Absent symptom", "Diseases", "Single leading disease", "Correct",
                "Marked Reliable", "Correct when Reliable", "Correct answers marked Reliable"],
               [[WORDING_SHORT[r["wording"]], COMPLETENESS_SHORT[r["completeness"]], ABSENT_SHORT[r["absent_variant"]],
                 r["diseases"], share(r["single_leader_share"]), *quality(r)] for r in summary["scenarios"]],
               text_columns=3),
        "### How often each check flags", "",
        *table(["Check", "Flagged cases", "Flagged", "Correct when flagged", "Correct when passed"],
               [[check_label(r["check"]), r["flagged_cases"], share(r["flagged_share"]),
                 share(r["correct_when_flagged"]), share(r["correct_when_passed"])] for r in summary["checks"]]),
        "### What does each check contribute?", "",
        *table(["Checks used", "Marked Reliable", "Correct when Reliable",
                "Incorrect answers marked Reliable (cases)", "Correct answers marked Reliable"],
               [[_variant_text(r), share(r["reliable_share"]), share(r["correct_when_reliable"], 2),
                 r["incorrect_reliable_cases"], share(r["correct_kept_reliable"])] for r in summary["contributions"]]),
        "## Mapping outcome per wording", "",
        *table(["Wording", "Expressions", "Not recognised", "Read as another concept"],
               [[WORDING_SHORT[r["wording"]], r["expressions"], share(r["abstained"]), share(r["misread"])]
                for r in summary["mapping"]]),
        "The cases are derived from the knowledge graph, not from patients; the figures do not measure clinical "
        "correctness.",
    ]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Notebook 02: threshold selection

SELECT_EYEBROW = "NeSy-X · UQM benchmark 02"
LIMIT_TEXT = {
    "borderline_acceptance": "C2: similarity above the threshold by at least",
    "ambiguous_mapping_margin": "C2: ahead of the next candidate by at least",
    "small_relative_lead": "C4: lead over the next disease of at least",
    "few_matched_symptoms": "C5: matching symptoms, at least",
}
LIMIT_SHORT = {"borderline_acceptance": "C2 similarity", "ambiguous_mapping_margin": "C2 margin",
               "small_relative_lead": "C4 lead", "few_matched_symptoms": "C5 symptoms"}
FIGURES = ("Lowest wording: the lowest share correct when Reliable among the three wordings. Missed errors: incorrect "
           "answers marked Reliable (cases). Correct kept: correct answers marked Reliable.")
SELECTION_NOTES = (
    "Only development cases with a single leading disease are used; the thresholds cannot change the status of the others.",
    "In these cases a denied symptom never rules out the target disease, so they cannot be used to select the "
    "thresholds for absent symptoms. The stress cases test those thresholds separately.",
)


def _limit_value(name: str, value: float) -> str:
    return f"{value:.0%}" if name == "small_relative_lead" else str(value)


def _setting_row(label: str, row: dict) -> dict:
    return {"label": label, **{name: _limit_value(name, value) for name, value in row["limits"].items()},
            "reliable_share": row["reliable_share"], "correct_when_reliable": row["correct_when_reliable"],
            "lowest": min(w["correct_when_reliable"] for w in row["wordings"].values()),
            "accepted": row["incorrect_reliable_cases"], "correct_kept_reliable": row["correct_kept_reliable"]}


def _setting_columns(label: str) -> list[dict]:
    return [_column("label", label, nowrap=True),
            *[_column(name, text, nowrap=True) for name, text in LIMIT_SHORT.items()],
            _percent("correct_when_reliable", "Correct when Reliable", precision=2),
            _percent("lowest", "Lowest wording", precision=2), _column("accepted", "Missed errors", "integer"),
            _percent("correct_kept_reliable", "Correct kept")]


def at_grid_edge(summary: dict) -> list[str]:
    """Thresholds whose selected value is the lowest or highest one tried."""
    edges = []
    for name, value in summary["selected"]["limits"].items():
        tried = [r["value"] for r in summary["sensitivity"] if r["limit"] == name]
        if name not in summary["fixed"] and value in (min(tried), max(tried)):
            edges.append(name)
    return edges


def _edge_note(summary: dict) -> list[str]:
    edges = at_grid_edge(summary)
    if not edges:
        return []
    return ["Selected at the edge of the values tried: " + ", ".join(LIMIT_SHORT[name] for name in edges)
            + ". These cases alone do not show where the best value lies."]


def grid_html(grid: dict, *, target: float, settings: int, cases: int, fixed: dict) -> str:
    """The values tried and the criterion."""
    rows = [{"limit": LIMIT_TEXT[name], "values": ", ".join(_limit_value(name, v) for v in grid[name]),
             "how": f"Fixed at {_limit_value(name, fixed[name])}" if name in fixed else "By the criterion",
             "setting": name} for name in LIMIT_TEXT]
    return render_report(eyebrow=SELECT_EYEBROW, title="Which thresholds are tried, and how is one setting chosen?", cards=[
        {"label": "Required: correct when Reliable, in every wording", "value": f"at least {target:.1%}",
         "tone": "selected"},
        {"label": "Settings tried", "value": settings, "format": "integer"},
        {"label": "Cases used", "value": cases, "format": "integer"},
    ], tables=[{"title": "Values tried", "rows": rows, "columns": [
        _column("limit", "Threshold"), _column("values", "Values"), _column("how", "How is it set?"), _column("setting", "Setting in policy.json")]}],
        notes=[SELECTION_NOTES[0], "The thresholds for absent symptoms are not selected; they keep the value of the "
                                   "current rules."])


def selection_html(summary: dict) -> str:
    """The current and the selected thresholds, and what other requirements would select."""
    rows = [_setting_row("Current", summary["current"]), {**_setting_row("Selected", summary["selected"]), "chosen": True}]
    rows[0]["chosen"] = False
    if summary["fixed"]:
        rows.append({**_setting_row("No threshold fixed", summary["unrestricted"]), "chosen": False})
    alternatives = [_setting_row(f"{a['target']:.1%}", a["result"]) for a in summary["alternatives"] if a["result"]]
    missing = [f"{a['target']:.1%}" for a in summary["alternatives"] if not a["result"]]
    return render_report(eyebrow=SELECT_EYEBROW, title="Which thresholds does the criterion select?", tables=[
        {"title": "Current and selected thresholds", "rows": rows, "highlight_key": "chosen", "description": FIGURES,
         "columns": _setting_columns("Thresholds")},
        {"title": "What would another requirement select?", "rows": alternatives,
         "columns": _setting_columns("Required")},
    ], notes=[*_edge_note(summary), SELECTION_NOTES[1],
              *([f"No setting meets a requirement of {', '.join(missing)}."] if missing else [])])


def sensitivity_html(summary: dict) -> str:
    """How the result changes when one threshold changes and the others stay as selected."""
    rows = [{**_setting_row("", r), "limit": LIMIT_SHORT[r["limit"]], "value": _limit_value(r["limit"], r["value"]),
             "selected": r["selected"]} for r in summary["sensitivity"]]
    return render_report(eyebrow=SELECT_EYEBROW, title="How much does each threshold matter?", tables=[
        {"title": "One threshold changed at a time", "rows": rows, "highlight_key": "selected", "description": FIGURES,
         "columns": [
            _column("limit", "Threshold", nowrap=True), _column("value", "Value", nowrap=True),
            *_setting_columns("")[len(LIMIT_SHORT) + 1:]]},
    ], notes=["The highlighted rows are the selected values."])


def cross_validation_html(summary: dict) -> str:
    """What the selection procedure achieves on diseases it has not seen."""
    result = summary["cross_validation"]
    rows = [{"wording": WORDING_SHORT[w], **r} for w, r in result["wordings"].items()]
    rows.append({"wording": "All", **result["overall"]})
    folds = [{"fold": f["fold"] + 1, **({n: _limit_value(n, v) for n, v in f["limits"].items()} if f["limits"]
                                        else dict.fromkeys(LIMIT_SHORT, "—"))} for f in result["folds"]]
    return render_report(eyebrow=SELECT_EYEBROW, title="Does the selection hold for diseases it has not seen?", tables=[
        {"title": "Result on the diseases left out", "rows": rows, "columns": [
            _column("wording", "Wording"), _percent("correct_when_reliable", "Correct when Reliable", precision=2),
            _column("incorrect_reliable_cases", "Incorrect answers marked Reliable (cases)", "integer"),
            _percent("correct_kept_reliable", "Correct answers marked Reliable")]},
        {"title": "Thresholds selected in each round", "rows": folds, "columns": [
            _column("fold", "Round", "integer"),
            *[_column(name, text, nowrap=True) for name, text in LIMIT_SHORT.items()]]},
    ], notes=["In each round the thresholds are selected without one group of diseases and measured on that group. "
              "Diseases with identical symptom lists stay in the same group."])


DENIAL_VARIANTS = {"reported": "Yes", "unreported": "No"}
DENIAL_NOTES = (
    "The stress cases are chosen because the mapping fails; they do not show how often this happens.",
    "Some of these expressions are near-synonyms of the symptom they are read as (e.g. breathing difficulty and "
    "breathing problems), so not every reading is a clinical error.",
)


def _denial_rows(rows: list[dict]) -> list[dict]:
    return [{**r, "threshold": f"{r['absent_threshold']:.2f}", "reported": DENIAL_VARIANTS[r["variant"]],
             "c2": r["flagged"]["mapping_confidence"], "c3": r["flagged"]["polarity_conflicts"],
             "c6": r["flagged"]["exclusions"]} for r in rows]


def denials_html(rows: list[dict]) -> str:
    """Wrong leaders caused by misread absent symptoms, and the checks that notice them."""
    return render_report(eyebrow=SELECT_EYEBROW, title="Are misread absent symptoms noticed?", tables=[
        {"title": "Wrong leading diseases caused by a misread denial", "rows": _denial_rows(rows),
         "description": "Flagged by: number of wrong leaders flagged by the check. Marked Reliable: errors missed.",
         "columns": [
             _column("threshold", "Mapping threshold", nowrap=True), _column("reported", "Symptom also reported"),
             _column("limits", "C2 thresholds", nowrap=True), _column("expressions", "Expressions", "integer"),
             _column("wrong_leaders", "Wrong leaders", "integer"), _column("c2", "Flagged by C2", "integer"),
             _column("c3", "Flagged by C3", "integer"), _column("c6", "Flagged by C6", "integer"),
             _column("reliable", "Marked Reliable", "integer")]},
    ], notes=[*DENIAL_NOTES])


def selection_saved_html(path: Path) -> str:
    """Where the selection was saved."""
    return render_report(eyebrow=SELECT_EYEBROW, title="Where was the selection saved?", tables=[
        {"title": "Saved files", "rows": [
            {"file": path.name, "content": "Search parameters, provenance and all figures", "path": str(path)},
            {"file": "results.md", "content": "The figures as Markdown", "path": str(path.parent / "results.md")}],
         "columns": [_column("file", "File"), _column("content", "Content"), _column("path", "Saved location")]},
    ], notes=["The UQM rules are not changed. To adopt thresholds, edit shared/uqm/policy.json by hand and give the rules "
              "a new version."])


def selection_markdown(selection: dict) -> str:
    """The threshold selection as Markdown, saved next to its JSON."""
    summary, parameters = selection["summary"], selection["parameters"]
    headings = ["Correct when Reliable", "Lowest of the three wordings", "Incorrect answers marked Reliable (cases)",
                "Correct answers marked Reliable"]

    def figures(row: dict) -> list[str]:
        r = _setting_row("", row)
        return [f"{r['correct_when_reliable']:.2%}", f"{r['lowest']:.2%}", str(r["accepted"]),
                f"{r['correct_kept_reliable']:.1%}"]

    def limits(row: dict) -> list[str]:
        return [_limit_value(name, row["limits"][name]) for name in LIMIT_SHORT]

    def table(names: list[str], rows: list[list[str]]) -> list[str]:
        return ["| " + " | ".join(names) + " |", "|---|" + "---:|" * (len(names) - 1),
                *["| " + " | ".join(r) + " |" for r in rows], ""]

    validation = summary["cross_validation"]
    held_out = [*((WORDING_SHORT[w], r) for w, r in validation["wordings"].items()), ("All", validation["overall"])]
    lines = [
        "# UQM threshold selection", "",
        f"Configuration `{selection['config']['name']}` · run `{selection['run_id']}` · part `{selection['split']}` · "
        f"current rules `{selection['policy']['version']}`", "",
        f"Criterion: among {summary['settings']} settings, those correct at least {summary['target']:.1%} of the time "
        "when Reliable in every wording; of these, the one marking the most correct answers Reliable."
        + "".join(f" Fixed beforehand: {LIMIT_SHORT[n]} at {_limit_value(n, v)}." for n, v in summary["fixed"].items()),
        "",
        "## Current and selected thresholds", "",
        *table(["Thresholds", *LIMIT_SHORT.values(), *headings],
               [[name, *limits(summary[key]), *figures(summary[key])]
                for name, key in (("Current", "current"), ("Selected", "selected"),
                                  *([("No threshold fixed", "unrestricted")] if summary["fixed"] else []))]),
        "## Other requirements", "",
        *table(["Required precision", *LIMIT_SHORT.values(), *headings],
               [[f"{a['target']:.1%}", *limits(a["result"]), *figures(a["result"])] if a["result"]
                else [f"{a['target']:.1%}", *["—"] * 8] for a in summary["alternatives"]]),
        "## One threshold changed at a time", "",
        *table(["Threshold", "Value", *headings],
               [[LIMIT_SHORT[r["limit"]], _limit_value(r["limit"], r["value"]) + (" (selected)" if r["selected"] else ""),
                 *figures(r)] for r in summary["sensitivity"]]),
        f"## Diseases left out ({parameters['folds']} rounds)", "",
        *table(["Wording", headings[0], headings[2], headings[3]],
               [[name, "—" if r["correct_when_reliable"] is None else f"{r['correct_when_reliable']:.2%}",
                 str(r["incorrect_reliable_cases"]),
                 "—" if r["correct_kept_reliable"] is None else f"{r['correct_kept_reliable']:.1%}"]
                for name, r in held_out]),
        "## Misread absent symptoms (stress cases)", "",
        *table(["Mapping threshold", "Symptom also reported", "C2 thresholds", "Expressions", "Wrong leaders", "Flagged by C2",
                "Flagged by C3", "Flagged by C6", "Marked Reliable"],
               [[str(r[key]) for key in ("threshold", "reported", "limits", "expressions", "wrong_leaders", "c2", "c3",
                                         "c6", "reliable")] for r in _denial_rows(summary["misread_denials"])]),
        "## Notes", "", *[f"- {note}" for note in [*_edge_note(summary), *SELECTION_NOTES, *DENIAL_NOTES]],
    ]
    return "\n".join(lines) + "\n"
