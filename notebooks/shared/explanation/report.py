"""Present the explanation using the shared notebook report theme (pipeline notebook 05)."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ..presentation import render_report

Record = Mapping[str, Any]
SECTION_NAMES = {"summary": "Summary", "why_this_result": "Why this result?", "reliability": "How far can it be trusted?",
                 "alternatives": "Other diseases", "next_steps": "What to ask next"}


def _column(key: str, label: str, **options: Any) -> dict:
    return {"key": key, "label": label, **options}


def _report(stage: str, title: str, **parts: Any) -> str:
    return render_report(eyebrow=f"NeSy-X · Pipeline 05 · {stage}", title=title, tables=parts.pop("tables", []), **parts)


def _join(values: list[str]) -> str:
    return ", ".join(values) or "—"


def brief_html(brief: Record) -> str:
    """What the LLM is told about the case."""
    roles = [("Leading", brief["leading_diseases"]), ("Alternative", brief["alternatives"])]
    diseases = [{"role": role, "disease": d["disease"], "matching": _join(d["patient_symptoms_it_explains"]),
                 "other": _join(d.get("its_other_symptoms_the_patient_did_not_mention", []))} for role, group in roles for d in group]
    diseases += [{"role": "Ruled out", "disease": d["disease"], "matching": _join(d["patient_symptoms_it_explains"]),
                  "other": "—"}
                 for d in brief["ruled_out_diseases"]]
    reasons = [{"kind": kind, "text": text} for kind, group in (("Reason for doubt", brief["reasons_for_doubt"]),
                                                               ("Remark", brief["remarks"])) for text in group]
    questions = [{"ask": _join(q["ask_about"]), "why": q["why"]} for q in brief["questions"]]
    return _report("Brief", "What is the LLM told?", cards=[
        {"label": "Status set by the UQM", "value": brief["status"], "tone": "selected"},
        {"label": "Patient has", "value": _join(brief["patient"]["has"])},
        {"label": "Patient denies", "value": _join(brief["patient"]["denies"])},
    ], tables=[
        {"title": "Diseases", "rows": diseases, "columns": [
            _column("role", "Role", nowrap=True), _column("disease", "Disease"),
            _column("matching", "Explains"), _column("other", "Not mentioned by the patient")]},
        {"title": "Reasons and remarks", "rows": reasons, "columns": [
            _column("kind", "Kind", nowrap=True), _column("text", "Sentence given to the LLM")]},
        {"title": "Questions", "rows": questions, "columns": [_column("ask", "Ask about"), _column("why", "Why")]},
    ], notes=["Scores, similarities, thresholds and severities are left out on purpose."])


def explanation_html(document: Record) -> str:
    """The text of the LLM next to the status set by the UQM, and the outcome of the checks."""
    verification, text = document["verification"], document["text"] or {}
    tables = [{"title": "Explanation", "rows": [{"section": SECTION_NAMES[name], "text": text.get(name) or "—"}
                                                 for name in SECTION_NAMES],
               "columns": [_column("section", "Section", nowrap=True), _column("text", "Text")]}]
    if verification["problems"]:
        tables.insert(0, {"title": "Problems found in the text", "rows": [{"problem": p} for p in verification["problems"]],
                          "columns": [_column("problem", "Problem")]})
    passed = verification["passed"]
    return _report("Explanation", "How is the result explained?", cards=[
        {"label": "Status set by the UQM", "value": document["from_uqm"]["status_label"], "tone": "selected"},
        {"label": "Automatic checks", "value": "Passed" if passed else "Not passed — do not use this text"},
        {"label": "Attempts", "value": verification["attempts"], "format": "integer"},
        {"label": "Model", "value": document["model"]["name"]},
    ], tables=tables, notes=[
        "The LLM writes only the text. The disease, the status and the questions come from notebooks 03 and 04.",
        "The checks compare names, the status and required points; they do not prove that every sentence is true."])


def export_html(document: Record, path: Path) -> str:
    """Describe the saved explanation after a successful write."""
    return _report("Export", "Which artifact was saved?", tables=[
        {"title": "Saved file", "rows": [{"file": path.name, "path": str(path),
                                          "purpose": "UQM conclusions, the text of the LLM and the outcome of the checks"}],
         "columns": [_column("file", "File"), _column("purpose", "Purpose"), _column("path", "Saved location")]},
        {"title": "Identity and links", "collapsed": True, "rows": [
            {"field": "Case identifier", "value": document["case_id"]},
            {"field": "Uncertainty result SHA-256", "value": document["sources"]["uqm_sha256"]},
            {"field": "Prompt version", "value": document["model"]["prompt_version"]}],
         "columns": [_column("field", "Recorded item"), _column("value", "Value")]},
    ], notes=["The fixed output path holds the latest case and is overwritten by later runs."])
