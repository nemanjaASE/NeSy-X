"""Present the uncertainty assessment using the shared notebook report theme.

These adapters display the rules, inputs and result of
``04-uncertainty-quantification.ipynb``, following the four steps of the UQM:
Check, Grade, Decide and Ask. They do not run checks, change the status or
write files; ``shared.uqm`` produces every value shown here.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from ..presentation import CardSpec, ColumnSpec, TableSpec, render_report
from .assessment import STATUSES
from .checks import CHECKS, REASON_CHECK
from .reasons import SEVERITY_ORDER

Record = Mapping[str, Any]

REASON_NAMES = {
    "unrecognised_symptom": "Symptom not recognised",
    "unrecognised_together": "Unrecognised symptoms together",
    "uncertain_mapping": "Uncertain symptom reading",
    "polarity_conflict": "Reported present and absent",
    "small_lead": "Small lead",
    "little_evidence": "Little supporting evidence",
    "exclusion_changes_leader": "Exclusion changes the leader",
    "unexplained_symptoms": "Symptoms the leader does not explain",
}
CHECK_RESULTS = {"flagged": ("Flagged", "selected"), "passed": ("Passed", "reference"),
                 "not_checked": ("Not checked", "neutral")}
SEVERITY_TONES = {"high": "selected", "medium": "reference", "low": "neutral"}
CHECK_CODES = {check.id: f"C{number}" for number, check in enumerate(CHECKS, start=1)}
CHECK_NAMES = {
    "recognition": "Recognition", "mapping_confidence": "Mapping confidence",
    "polarity_conflicts": "Polarity conflicts", "lead": "Lead", "evidence_amount": "Evidence amount",
    "exclusions": "Exclusions", "explained_symptoms": "Explained symptoms",
}


def check_label(check_id: str) -> str:
    """Return the label used for a check in every report, e.g. ``C6 Exclusions``."""
    return f"{CHECK_CODES[check_id]} {CHECK_NAMES[check_id]}"


def _column(key: str, label: str, **options: Any) -> ColumnSpec:
    return {"key": key, "label": label, **options}


def _report(stage: str, title: str, *, tables: Sequence[TableSpec] = (),
            cards: Sequence[CardSpec] = (), notes: Sequence[str] = (), subtitle: str = "") -> str:
    return render_report(eyebrow=f"NeSy-X · Pipeline 04 · {stage}", title=title,
                         subtitle=subtitle, tables=tables, cards=cards, notes=notes)


def _badge(label: str, tone: str) -> list[dict]:
    return [{"label": label, "tone": tone}]


def _severity(*levels: str) -> list[dict]:
    return [{"label": level.capitalize(), "tone": SEVERITY_TONES[level]} for level in levels]


def _check_rows(t: Mapping[str, Any]) -> list[dict]:
    rows = {
        "recognition": ("Symptom reading", "Every reported symptom was mapped to an ontology concept.",
                        "Symptom not recognised", ("medium", "low")),
        "mapping_confidence": ("Symptom reading",
         f"Every mapping is far enough above its acceptance threshold (present symptoms {t['borderline_acceptance']}, "
         f"absent {t['absent_borderline_acceptance']}) and ahead of the next candidate (present "
         f"{t['ambiguous_mapping_margin']}, absent {t['absent_ambiguous_mapping_margin']}).", "Uncertain symptom reading",
         ("medium", "low")),
        "polarity_conflicts": ("Symptom reading", "No symptom is reported both present and absent.",
                               "Reported present and absent", ("high",)),
        "lead": ("Ranking", f"The leader is at least {t['small_relative_lead']:.0%} ahead of the next disease.",
         "Small lead", ("medium",)),
        "evidence_amount": ("Ranking", f"The leader matches at least {t['few_matched_symptoms']} reported symptoms.",
         "Little supporting evidence", ("medium",)),
        "exclusions": ("Exclusions and fit",
         "No disease that scores higher than the leader was ruled out by an uncertainly read absent symptom.",
         "Exclusion changes the leader", ("high",)),
        "explained_symptoms": ("Exclusions and fit",
         "Every reported present symptom is in the leader's profile; symptoms linked to no disease are named.",
         "Symptoms the leader does not explain", ("low",)),
    }
    return [{"code": CHECK_CODES[check.id], "check": CHECK_NAMES[check.id], "group": rows[check.id][0],
             "passes": rows[check.id][1], "reason": rows[check.id][2], "severity": _severity(*rows[check.id][3])}
            for check in CHECKS]


SEVERITY_ROWS = [
    ("high", "The suggested disease may be the wrong one.",
     "A disease with a higher score was ruled out because of a symptom that may have been misread.",
     "The status cannot be Reliable."),
    ("medium", "The suggestion stands, but it is weaker than it appears.",
     "The leader is only slightly ahead of the next disease.", "The status cannot be Reliable."),
    ("low", "Worth knowing, but no reason to doubt the suggestion.",
     "A reported symptom is not in the leader's profile: the patient may have a second condition, or the "
     "profile in the graph may be incomplete.", "None."),
]
STATUS_RULES = [
    ("No disease was suggested.", "insufficient_evidence"),
    ("Several diseases share the top score.", "cannot_distinguish"),
    ("At least one reason is High or Medium.", "uncertain"),
    ("Otherwise (no reasons, or only Low ones).", "reliable"),
]
RULE_SOURCES = ("Inference result", "Inference result", "Reasons", "Reasons")
FOLLOW_UP_ROWS = [
    ("Confirm that it is really absent",
     "A disease with a higher score was ruled out by an absent symptom that may have been misread (C6).",
     "That absent symptom.",
     "If the patient does have it, the ruled-out disease returns and takes first place."),
    ("Would support the leader", "The status is Uncertain.",
     "Symptoms of the leading disease that the patient did not mention.",
     "A yes strengthens the leader. A no rules it out, because a symptom reported as absent excludes every "
     "disease that has it."),
    ("Would point to an alternative",
     "The leader is only slightly ahead (C4), or several diseases share the top score.",
     "Symptoms that only one of the close diseases has.", "A yes strengthens that disease; a no rules it out."),
    ("No symptom can help", "The diseases sharing the top score have identical symptom lists in the graph.",
     "Nothing.", "No answer can separate them; this is a limit of the knowledge graph, not of the patient's answers."),
]


def steps_html(policy: Record) -> str:
    """Show the checks, severities, status rules and follow-up questions with the loaded thresholds."""
    thresholds = policy["thresholds"]
    return _report("Method", "How does the UQM reach a status?", tables=[
        {"title": "Step 1 · Check: seven checks on the case", "rows": _check_rows(thresholds),
         "description": "Output: checks. Each check is passed, flagged (it adds a reason) or not checked: C5 and "
                        "C7 need a leading disease, C4 a single one.",
         "columns": [_column("code", "ID", nowrap=True), _column("check", "Check"), _column("group", "Group"),
                     _column("passes", "Passes when"), _column("reason", "Reason if flagged"),
                     _column("severity", "Severity", format="badges", nowrap=True)]},
        {"title": "Step 2 · Grade: every flag becomes a reason with a severity", "rows": [
            {"severity": _severity(level), "meaning": meaning, "example": example, "effect": effect}
            for level, meaning, example, effect in SEVERITY_ROWS],
         "description": "Output: reasons, each with a severity, a message and its evidence.",
         "columns": [_column("severity", "Severity", format="badges", nowrap=True), _column("meaning", "What does the problem mean?"),
                     _column("example", "Example"), _column("effect", "Effect on the status")]},
        {"title": "Step 3 · Decide: the first rule that applies sets the status", "rows": [
            {"order": order, "rule": rule, "source": source, "status": STATUSES[status][0],
             "reliable": status == "reliable"}
            for order, ((rule, status), source) in enumerate(zip(STATUS_RULES, RULE_SOURCES), start=1)],
         "highlight_key": "reliable", "description": "Output: status.",
         "columns": [_column("order", "Order", format="integer"), _column("rule", "Rule"),
                     _column("source", "Reads"), _column("status", "Status")]},
        {"title": "Step 4 · Ask: questions that could confirm or change the result", "rows": [
            {"question": question, "when": when, "about": about, "change": change}
            for question, when, about, change in FOLLOW_UP_ROWS],
         "description": "Output: follow_up.",
         "columns": [_column("question", "Question"), _column("when", "When is it asked?"),
                     _column("about", "Ask the patient about"), _column("change", "What does the answer change?")]},
    ], notes=[
        "C1 and C2 are Medium when another reading of the symptom (no concept, or another candidate) would "
        "make a different disease lead, and Low otherwise. Unrecognised symptoms are also tested together.",
        "Lead = (score of the 1st disease − score of the 2nd) / score of the 1st.",
        "C6 flags an exclusion only when the absent symptom that caused it is uncertain under C2: a "
        "confidently read absent symptom justifies the exclusion.",
        "Rules 1 and 2 of Step 3 read the inference result directly; they are not checks. A tie is decided "
        "before the reasons because, with a tie, there is no single leader to assess.",
    ])


def _threshold_rows(policy: Record) -> list[dict]:
    t, follow_up = policy["thresholds"], policy["max_follow_up_symptoms"]
    absent_checks = f"{check_label('mapping_confidence')}; {check_label('exclusions')}"
    rows = [
        (check_label("mapping_confidence"),
         f"A present symptom is uncertain if its similarity is less than {t['borderline_acceptance']} above the "
         "acceptance threshold.", "borderline_acceptance"),
        (check_label("mapping_confidence"),
         f"A present symptom is uncertain if the next candidate is less than {t['ambiguous_mapping_margin']} below "
         "the best one.", "ambiguous_mapping_margin"),
        (absent_checks,
         f"An absent symptom is uncertain if its similarity is less than {t['absent_borderline_acceptance']} above "
         "the acceptance threshold.", "absent_borderline_acceptance"),
        (absent_checks,
         f"An absent symptom is uncertain if the next candidate is less than {t['absent_ambiguous_mapping_margin']} "
         "below the best one.", "absent_ambiguous_mapping_margin"),
        (check_label("lead"),
         f"The lead is small if the leader is less than {t['small_relative_lead']:.0%} ahead of the next disease.",
         "small_relative_lead"),
        (check_label("evidence_amount"),
         f"The evidence is thin if the leader matches fewer than {t['few_matched_symptoms']} reported symptoms.",
         "few_matched_symptoms"),
        ("Step 4 · Ask",
         f"Each question lists at most {follow_up} symptoms and compares at most {follow_up} diseases.",
         "max_follow_up_symptoms"),
    ]
    return [{"used_by": used_by, "rule": rule, "setting": setting} for used_by, rule, setting in rows]


def thresholds_html(policy: Record) -> str:
    """State every configurable threshold as a rule with its loaded value and the step that uses it."""
    return _report("Thresholds", "Which thresholds decide when a check is flagged?", cards=[
        {"label": "Rule version", "value": policy["version"]},
        {"label": "How the values were set",
         "value": "By judgement (provisional)" if policy.get("status") == "provisional" else policy.get("status") or "—"},
    ], tables=[
        {"title": "Loaded thresholds", "rows": _threshold_rows(policy),
         "columns": [_column("used_by", "Used by"), _column("rule", "Rule with the loaded value"),
                     _column("setting", "Setting in shared/uqm/policy.json")]},
    ], notes=[
        "The thresholds for present symptoms (C2) and the evidence threshold (C5) were selected on development cases "
        "of the UQM benchmark; the lead (C4) and the thresholds for absent symptoms were set by judgement.",
        "When a value in the policy file changes, change the rule version by hand. Every result records the "
        "version and the values.",
    ])


def inputs_html(trace: Record, inference: Record, *, trace_path: Path, inference_path: Path) -> str:
    """Show what the assessment reads from notebooks 02 and 03."""
    matches = trace["matches"]
    accepted = sum(m["decision"] == "accepted" for m in matches)
    knowledge = (inference.get("knowledge") or {}).get("symptom_disease_counts")
    return _report("Inputs", "What does the assessment read?", cards=[
        {"label": "Reported findings", "value": len(matches), "format": "integer"},
        {"label": "Recognised", "value": accepted, "format": "integer"},
        {"label": "Not recognised", "value": len(matches) - accepted, "format": "integer"},
        {"label": "Included diseases", "value": len(inference["included"]), "format": "integer"},
        {"label": "Excluded diseases", "value": len(inference["excluded"]), "format": "integer"},
        {"label": "Symptom links available", "value": "yes" if knowledge is not None else "no"},
    ], tables=[{"title": "Source files", "rows": [
        {"stage": "02 Semantic mapping", "file": trace_path.name, "schema": trace["schema_version"],
         "content": "Every finding: polarity, decision, similarity, threshold and margin."},
        {"stage": "03 Disease inference", "file": inference_path.name, "schema": inference["schema_version"],
         "content": "Included and excluded diseases with ranks and tie groups; diseases linked to each symptom."},
    ], "columns": [_column("stage", "Stage"), _column("file", "File"), _column("schema", "Schema"),
                   _column("content", "What is used")]}],
        subtitle=f"Case {inference['case_id']}",
        notes=["The inference result records the SHA-256 of the mapping trace; the two files are checked to "
               "belong to the same run before the assessment starts."])


STATUS_ORDER = ("insufficient_evidence", "cannot_distinguish", "uncertain", "reliable")


def _severity_counts(result: Record) -> dict[str, int]:
    return {level: sum(r["severity"] == level for r in result["reasons"]) for level in SEVERITY_ORDER}


def _decision_rows(result: Record) -> list[dict]:
    """Walk through the status rules in order and state why each applies or not."""
    decided = STATUS_ORDER.index(result["status"])
    counts = _severity_counts(result)
    leading = len(result["leading"])
    answers = [
        "Yes: no disease matches enough reported symptoms." if decided == 0
        else "No: at least one disease was suggested.",
        f"Yes: {leading} diseases share the top score." if leading > 1 else "No: one disease has the top score.",
        f"Yes: {counts['high']} High and {counts['medium']} Medium." if counts["high"] + counts["medium"]
        else "No: no High or Medium reason.",
        "Yes: only Low reasons." if counts["low"] else "Yes: no reasons.",
    ]
    return [{"order": index + 1, "rule": rule,
             "answer": answer if index <= decided else "Not reached: an earlier rule decided the status.",
             "status": STATUSES[STATUS_ORDER[index]][0], "decided": index == decided}
            for index, ((rule, _), answer) in enumerate(zip(STATUS_RULES, answers))]


def _evidence_text(evidence: Mapping[str, Any]) -> str:
    parts = []
    for key, value in evidence.items():
        if value is None or value == []:
            continue
        if isinstance(value, float):
            value = f"{value:.4g}"
        elif isinstance(value, (list, tuple)):
            value = ", ".join(map(str, value))
        parts.append(f"{key.replace('_', ' ')}: {value}")
    return "; ".join(parts) or "—"


def _disease_rows(result: Record) -> list[dict]:
    return ([{"role": "Leading", "rank": d["rank"], "disease": d["disease"], "score": d["normalized_score"],
              "leading": True} for d in result["leading"]]
            + [{"role": "Alternative", "rank": d["rank"], "disease": d["disease"], "score": d["normalized_score"],
                "leading": False} for d in result["alternatives"]])


def _reason_check(reason: Record) -> str:
    check_id = REASON_CHECK.get(reason["id"])
    return CHECK_CODES[check_id] if check_id else "—"


def checks_html(result: Record) -> str:
    """Steps 1 and 2: the outcome of every check and the graded reasons with their evidence."""
    outcomes = [c["result"] for c in result["checks"]]
    counts = _severity_counts(result)
    added = {c["check"]: sum(REASON_CHECK.get(r["id"]) == c["check"] for r in result["reasons"])
             for c in result["checks"]}
    checks = [{"code": CHECK_CODES[c["check"]], "check": CHECK_NAMES[c["check"]], "description": c["description"],
               "result": _badge(*CHECK_RESULTS[c["result"]]), "reasons": added[c["check"]]}
              for c in result["checks"]]
    reasons = [{"code": _reason_check(r), "severity": _severity(r["severity"]),
                "reason": REASON_NAMES.get(r["id"], r["id"]), "explanation": r["message"],
                "evidence": _evidence_text(r["evidence"])}
               for r in result["reasons"]]
    return _report("Check and grade", "Which problems were found, and how severe are they?", cards=[
        {"label": "Checks passed", "value": f"{outcomes.count('passed')} of {len(outcomes)}"},
        {"label": "Checks flagged", "value": outcomes.count("flagged"), "format": "integer"},
        {"label": "Not checked", "value": outcomes.count("not_checked"), "format": "integer"},
        {"label": "Reasons", "value": f"{counts['high']} High · {counts['medium']} Medium · {counts['low']} Low"},
    ], tables=[
        {"title": "Step 1 · Check", "rows": checks,
         "description": "Output: checks. A flagged check adds one or more reasons.",
         "columns": [_column("code", "ID", nowrap=True), _column("check", "Check"), _column("description", "What is checked"),
                     _column("result", "Result", format="badges", nowrap=True),
                     _column("reasons", "Reasons added", format="integer")]},
        {"title": "Step 2 · Grade", "rows": reasons,
         "description": "Output: reasons, most severe first, each with the evidence it is based on.",
         "columns": [_column("code", "Check", nowrap=True), _column("severity", "Severity", format="badges", nowrap=True),
                     _column("reason", "Reason"), _column("explanation", "Explanation"),
                     _column("evidence", "Evidence")]},
    ], subtitle=f"Case {result['case_id']}",
        notes=["High and Medium reasons prevent a Reliable status; Low reasons are reported but do not affect it.",
               "The same evidence is saved with each reason in uqm_result.json."])


def status_html(result: Record) -> str:
    """Step 3: how the status rules led to the status, with the leading disease and closest alternatives."""
    decided = STATUS_ORDER.index(result["status"]) + 1
    return _report("Decide", "How far can this result be trusted?", cards=[
        {"label": "Status", "value": result["status_label"], "tone": "selected"},
        {"label": "Decided by", "value": f"Rule {decided} of {len(STATUS_ORDER)}"},
        {"label": "Leading disease", "value": ", ".join(d["disease"] for d in result["leading"]) or "—"},
    ], tables=[
        {"title": "Step 3 · Decide", "rows": _decision_rows(result), "highlight_key": "decided",
         "description": "Output: status. The rules are applied in order; the first rule that applies decides.",
         "columns": [_column("order", "Order", format="integer"), _column("rule", "Rule"),
                     _column("answer", "Does it apply to this case?"), _column("status", "Status if it applies")]},
        {"title": "Leading disease and closest alternatives", "rows": _disease_rows(result),
         "highlight_key": "leading",
         "columns": [_column("role", "Role"), _column("rank", "Rank"), _column("disease", "Disease"),
                     _column("score", "Normalized score", format="decimal", precision=2)]},
    ], subtitle=f"Case {result['case_id']}",
        notes=[result["status_description"],
               "The status does not change the ranking. Scores rank diseases; they are not probabilities."])


def _question(item: Record, leader: str) -> str:
    if item["type"] == "confirm_absent":
        return "Confirm that it is really absent"
    if item["type"] == "support_leader":
        return f"Would support {leader}"
    if item["type"] == "distinguish":
        return f"Would point to {item['disease']}"
    return "No symptom can help"


def follow_up_html(result: Record) -> str:
    """Step 4: the questions whose answers could confirm or change the result, most important first."""
    leader = ", ".join(d["disease"] for d in result["leading"])
    rows = [{"order": index, "question": _question(item, leader),
             "ask_about": ", ".join(item["ask_about"]) or "—", "why": item["why"]}
            for index, item in enumerate(result["follow_up"], start=1)]
    return _report("Ask", "What should be asked next?", tables=[{
        "title": "Step 4 · Ask", "rows": rows,
        "description": "Output: follow_up. A Reliable result has no questions.",
        "columns": [_column("order", "#", format="integer"), _column("question", "Purpose"),
                    _column("ask_about", "Ask about"), _column("why", "Why")],
    }], notes=["Questions come from the knowledge graph, not from clinical guidelines; they show which "
               "information would change or confirm the result."])


def export_html(document: Record, path: Path) -> str:
    """Describe the saved uncertainty result after a successful write."""
    return _report("Export", "Which artifact was saved?", tables=[{
        "title": "Saved file", "rows": [{"file": path.name, "path": str(path),
                                         "purpose": "Checks, reasons, status and follow-up for the XAI explanation"}],
        "columns": [_column("file", "File"), _column("purpose", "Purpose"), _column("path", "Saved location")],
    }, {
        "title": "Identity and links", "collapsed": True, "rows": [
            {"field": "Case identifier", "value": document["case_id"]},
            {"field": "Mapping trace SHA-256", "value": document["inputs"]["mapping_sha256"]},
            {"field": "Inference result SHA-256", "value": document["sources"]["inference_sha256"]},
            {"field": "Rule version", "value": document["policy"]["version"]},
        ], "columns": [_column("field", "Recorded item"), _column("value", "Value")],
    }], notes=["The fixed output path holds the latest case and is overwritten by later runs."])
