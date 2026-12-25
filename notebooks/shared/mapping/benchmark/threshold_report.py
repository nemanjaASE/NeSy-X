"""Prepare threshold-analysis data for the shared notebook presentation layer.

These functions label and arrange existing results. Threshold selection, model
inference, reference scoring, and diagnostic calculations remain elsewhere.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ...presentation import CardSpec, ColumnSpec, TableSpec, render_report

_MAPPING_GROUPS = ("SYNONYM", "PARAPHRASE", "TYPO")
_EYEBROW = "NeSy-X · Benchmark 02"
_THRESHOLD_NOTE = (
    "Table thresholds are rounded to six decimals for display only. Exact policy "
    "values appear in the cards and threshold hover text."
)
_COUNTS_NOTE = (
    "Each metric percentage is accompanied by its numerator / denominator. "
    "A dash denotes an undefined rate, not zero error."
)


def _rate(key: str, label: str, numerator: str, denominator: str) -> ColumnSpec:
    return {
        "key":key, "label":label, "format":"percent",
        "numerator_key":numerator, "denominator_key":denominator,
        "help":f"{numerator} / {denominator}",
    }


def _policies(report: Mapping[str, Any]) -> list[CardSpec]:
    return [
        {"label":"Fixed reference threshold", "value":repr(report["fixed_threshold"]), "tone":"reference"},
        {"label":report.get("selected_policy_label", "Development-selected") + " threshold", "value":repr(report["selected_threshold"]), "tone":"selected"},
    ]


def _checkpoint_tables(rows: list[dict], fixed: float, selected: float) -> list[TableSpec]:
    """Arrange checkpoint rows by group while preserving explicit policy labels."""
    tables = []
    for group in (*_MAPPING_GROUPS, "NO_MATCH", "ALL_NON_EXACT"):
        prepared = []
        for source in rows:
            if source["group"] != group:
                continue
            row = dict(source)
            badges = []
            if "policy" in row:
                # Equal thresholds still represent two separately named policies.
                if row["policy"] not in {"fixed", "development_selected"}:
                    raise ValueError("Unknown threshold policy in comparison rows.")
                is_fixed = row["policy"] == "fixed"
                is_selected = row["policy"] == "development_selected"
            else:
                is_fixed = row["threshold"] == fixed
                is_selected = row["threshold"] == selected
            if is_fixed:
                badges.append({"label":"Fixed", "tone":"reference"})
            if is_selected:
                badges.append({"label":"Selected", "tone":"selected"})
            row["policy_badges"] = badges or [{"label":"Checkpoint", "tone":"neutral"}]
            row["is_selected"] = is_selected
            prepared.append(row)
        if not prepared:
            continue
        counts = {row["cases"] for row in prepared}
        if len(counts) != 1:
            raise ValueError("Threshold comparisons must use the same case count within each group.")
        columns: list[ColumnSpec] = [
            {"key":"threshold", "label":"Threshold", "format":"threshold"},
            {"key":"policy_badges", "label":"Policy", "format":"badges"},
        ]
        if group == "NO_MATCH":
            columns.extend([
                {"key":"rejected", "label":"Correctly rejected", "format":"integer"},
                {"key":"accepted", "label":"Incorrectly accepted", "format":"integer"},
                _rate("acceptance_rate", "False acceptance (%) ↓", "accepted", "cases"),
            ])
            description = "Reference action: reject. False acceptance uses all NO_MATCH examples as its denominator."
        else:
            columns.extend([
                _rate("acceptance_rate", "Accepted (%)", "accepted", "cases"),
                {"key":"correct_accepted", "label":"Correct accepted", "format":"integer"},
                {"key":"wrong_accepted", "label":"Wrong accepted", "format":"integer"},
                _rate("accepted_error_rate", "Error among accepted (%) ↓", "wrong_accepted", "accepted"),
            ])
            description = "Reference action: map to the expected ontology URI."
        pooled = group == "ALL_NON_EXACT"
        if pooled:
            description = "All four groups combined. Rates are influenced by group sizes; this is not the macro selection objective."
        tables.append({
            "title":"Pooled overview · ALL_NON_EXACT" if pooled else group,
            "sample_size":counts.pop(), "description":description,
            "rows":prepared, "columns":columns,
            "collapsed":pooled, "highlight_key":"is_selected",
        })
    return tables


def inputs_html(source_path: str | Path, result: dict, split: dict) -> str:
    """Describe the already validated source run and stored partition counts."""
    groups = (*_MAPPING_GROUPS, "NO_MATCH", "EXACT", *(["LLM"] if "LLM" in split["counts"]["control"] else []))
    rows = []
    for partition, label in (("development", "Development"), ("test", "Retrospective test"), ("control", "Controls")):
        counts = split["counts"][partition]
        rows.append({"partition":label, "cases":sum(counts.values()), **{g:counts.get(g, 0) for g in groups}})
    columns: list[ColumnSpec] = [
        {"key":"partition", "label":"Partition"},
        {"key":"cases", "label":"Cases", "format":"integer"},
        *[{"key":g, "label":g, "format":"integer"} for g in groups],
    ]
    return render_report(
        title="Analysis inputs", eyebrow=_EYEBROW,
        subtitle=f"Configuration: {result['config_name']}",
        tables=[
            {"title":"Stored partition", "rows":rows, "columns":columns},
            {"title":"Source run", "rows":[
                {"field":"Model", "value":result["model"]},
                {"field":"Revision", "value":result["model_revision"]},
                {"field":"Run", "value":result["run_id"]},
                {"field":"Result file", "value":str(source_path)},
            ], "columns":[{"key":"field", "label":"Field"}, {"key":"value", "label":"Value"}]},
        ],
        notes=[split["note"]],
    )


def _summary_tables(summary: dict, title: str) -> list[TableSpec]:
    """Map existing metric counters to their documented denominators."""
    mappings = [dict(summary[group], group=group) for group in _MAPPING_GROUPS]
    return [
        {"title":f"{title} · mapping", "rows":mappings, "columns":[
            {"key":"group", "label":"Group"},
            {"key":"total", "label":"Cases", "format":"integer"},
            _rate("top1_accuracy", "Top-1 accuracy (%)", "correct_top1", "map_cases"),
            _rate("accepted_mapping_precision", "Accepted precision (%)", "correct_accepted", "accepted_evaluated"),
            _rate("correct_mapping_recall", "Correct mapping recall (%)", "correct_accepted", "map_cases"),
            _rate("acceptance_rate", "Acceptance (%)", "accepted", "total"),
        ]},
        {"title":f"{title} · rejection", "rows":[dict(summary["NO_MATCH"], group="NO_MATCH")], "columns":[
            {"key":"group", "label":"Group"},
            {"key":"reject_cases", "label":"Cases", "format":"integer"},
            {"key":"correct_rejections", "label":"Correctly rejected", "format":"integer"},
            {"key":"false_acceptances_on_reject", "label":"Incorrectly accepted", "format":"integer"},
            _rate("no_match_false_acceptance_rate", "False acceptance (%) ↓", "false_acceptances_on_reject", "reject_cases"),
        ]},
    ]


def selection_html(analysis: dict) -> str:
    """Display the development objective and both selected-threshold summaries.

    Empty EXACT control rows are omitted from the two evaluated partitions.
    All counters and rates come directly from ``analyze_threshold``.
    """
    objective = analysis["development_selection"]
    return render_report(
        title="Threshold selection results", eyebrow=_EYEBROW,
        subtitle=f"Configuration: {analysis['config_name']} · The same development-selected threshold is applied to both partitions.",
        cards=[
            {"label":"Selected threshold", "value":repr(analysis["selected_threshold"]), "tone":"selected"},
            {"label":"Development macro decision accuracy", "value":objective["macro_decision_accuracy"], "format":"percent"},
            {"label":"Development pooled accepted precision", "value":objective["accepted_mapping_precision"], "format":"percent"},
            {"label":"Development NO_MATCH false acceptance", "value":objective["no_match_false_acceptance_rate"], "format":"percent"},
        ],
        tables=[
            *_summary_tables(analysis["development_summary"], "Development"),
            *_summary_tables(analysis["test_summary"], "Retrospective test"),
        ],
        notes=[
            _COUNTS_NOTE,
            "The primary objective weights the four development groups equally. Pooled precision is used only to break objective ties, followed by the higher threshold.",
            "Test examples do not select the threshold. EXACT examples remain controls and are excluded from these tables.",
            "Top-1 accuracy is independent of threshold. Acceptance is an operating-point measure, not an accuracy measure.",
        ],
    )


def development_table_html(report: dict) -> str:
    """Display development checkpoints with the shared report theme."""
    rows = sorted(report["development_checkpoints"], key=lambda row:row["threshold"])
    return render_report(
        title="Development threshold diagnostics", eyebrow=_EYEBROW,
        subtitle=f"Configuration: {report['config_name']} · Development examples · EXACT controls excluded",
        cards=_policies(report),
        tables=_checkpoint_tables(rows, report["fixed_threshold"], report["selected_threshold"]),
        notes=[
            _COUNTS_NOTE, _THRESHOLD_NOTE,
            "Error among accepted = wrong accepted / accepted. Lower error rates are better; acceptance rate has no preferred direction.",
            "Display checkpoints do not change the selected threshold. These are descriptive development estimates based on dataset references.",
        ],
    )


def test_comparison_html(report: dict) -> str:
    """Compare only the fixed and already selected policies on test examples."""
    rows = [
        row for policy in ("fixed", "development_selected")
        for row in report["fixed_policy_comparison"]
        if row["partition"] == "test" and row["policy"] == policy
    ]
    return render_report(
        title="Retrospective test · two threshold policies", eyebrow=_EYEBROW,
        subtitle=f"Configuration: {report['config_name']} · Both policies use the same test examples.",
        cards=_policies(report),
        tables=_checkpoint_tables(rows, report["fixed_threshold"], report["selected_threshold"]),
        notes=[
            _COUNTS_NOTE, _THRESHOLD_NOTE,
            f"Selected policy: {report.get('selected_policy_label', 'Development-selected')}. It was chosen on development; display checkpoints are excluded from this test comparison.",
            "Read correct and wrong accepted counts together. These inspected test results must not be used to retune the reported threshold.",
            "The dataset is synthetic and ontology-derived; this is retrospective exploratory evaluation.",
        ],
    )


__all__ = ["inputs_html", "selection_html", "development_table_html", "test_comparison_html"]
