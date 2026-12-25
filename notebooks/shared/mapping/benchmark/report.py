"""Render benchmark and cost-sensitive threshold selection evidence with the shared research-report theme."""

from __future__ import annotations

from collections import Counter
import math

from ...presentation import render_report
from .exports import llm_outcomes
from .protocol import GROUPS, LLM_GROUP, SCORED


def _col(key, label, format="text", **extra):
    return {"key": key, "label": label, "format": format, **extra}


def _rate(key, label, numerator, denominator):
    return _col(
        key, label, "percent", numerator_key=numerator, denominator_key=denominator
    )


def _render(title, tables, *, cards=(), notes=(), subtitle="", sections=(), eyebrow="NeSy-X · Benchmark 01"):
    return render_report(
        title=title,
        eyebrow=eyebrow,
        tables=tables,
        cards=cards,
        notes=notes,
        subtitle=subtitle,
        sections=sections,
    )


def configuration_html(config: dict) -> str:
    """Show effective retrieval settings without modifying the config snapshot."""
    rows = [{"setting": key, "value": value} for key, value in config.items()]
    if "top_k" not in config:
        rows.append({"setting": "top_k (default)", "value": 5})
    return _render(
        "Which configuration will be evaluated?",
        [
            {
                "title": "Configuration",
                "rows": rows,
                "columns": [_col("setting", "Setting"), _col("value", "Value")],
            }
        ],
        notes=[
            "The fixed cutoff applies to all expressions. The dataset has no present/absent polarity.",
            "Threshold-selection settings are recorded separately; they do not overwrite the fixed reference cutoff.",
        ],
    )


LLM_COLUMNS = [
    _col("with_symptom", "With a symptom", "integer"),
    _col("correct", "Mapped correctly", "integer"),
    _col("wrong", "Mapped wrongly", "integer"),
    _col("abstained", "Abstained", "integer"),
    _col("without_symptom", "Without a symptom", "integer"),
    _col("correctly_rejected", "Correctly rejected", "integer"),
]


def inputs_html(cases: list[dict], ontology: list[dict], identities: dict) -> str:
    """Show input counts and exact file fingerprints after validation."""
    counts = Counter(c["group"] for c in cases)
    pending = Counter(c["group"] for c in cases if c["annotation_status"] not in SCORED)
    return _render(
        "What is being evaluated?",
        [
            {
                "title": "Evaluation groups",
                "rows": [
                    {"group": g, "cases": counts[g], "pending": pending[g]}
                    for g in (*GROUPS, LLM_GROUP) if g in GROUPS or counts[g]
                ],
                "columns": [
                    _col("group", "Group"),
                    _col("cases", "Cases", "integer"),
                    _col("pending", "Unscored references", "integer"),
                ],
            },
            {
                "title": "Input fingerprints",
                "collapsed": True,
                "rows": [
                    {"item": key, "value": value} for key, value in identities.items()
                ],
                "columns": [_col("item", "Item"), _col("value", "Value")],
            },
        ],
        cards=[
            {"label": "Expressions", "value": len(cases), "format": "integer"},
            {
                "label": "Candidate concepts",
                "value": len(ontology),
                "format": "integer",
            },
        ],
        notes=[
            "EXACT is a catalogue control. Threshold selection uses only scored non-EXACT development examples.",
            *(["LLM contains expressions written by the extraction model. It is reported separately and never used for choosing a threshold."]
              if counts[LLM_GROUP] else []),
        ],
    )


def predictions_html(
    cases: list[dict], predictions: list[dict], *, case_id: str | None = None
) -> str:
    """Render a complete mapping report for each selected example.

    Show the requested case, or the first three when ``case_id`` is None.
    Each report includes the group, input expression, reference label/URI,
    top-1 candidate, threshold decision and retained alternatives.

    Cases and predictions must be aligned in dataset order. Reference
    annotations are displayed for inspection only; this function does not
    rerun inference, rescore predictions or modify either input collection.
    """
    if len(cases) != len(predictions):
        raise ValueError("Cases and predictions must be aligned.")
    pairs = list(zip(cases, predictions, strict=True))
    selected = (
        [(c, p) for c, p in pairs if c["id"] == case_id]
        if case_id is not None
        else pairs[:3]
    )
    if case_id is not None and not selected:
        raise ValueError("Requested inspection case ID is absent from the dataset.")
    if not selected:
        return _render("Mapping inspection", [], subtitle="No examples available.")

    reports = []
    for case, prediction in selected:
        expected_action = {
            "map": "Map to the reference URI",
            "reject": "Reject mapping to this catalogue",
        }.get(case.get("expected_action"), "Reference awaiting review")
        tables = [
            {
                "title": "Reference and top-1 candidate",
                "description": f"Expected action: {expected_action}.",
                "rows": [
                    {
                        "field": "Label",
                        "reference": case.get("expected_label"),
                        "candidate": prediction["mapped_symptom"],
                    },
                    {
                        "field": "URI",
                        "reference": case.get("expected_uri"),
                        "candidate": prediction["mapped_uri"],
                    },
                ],
                "columns": [
                    _col("field", "Field"),
                    _col("reference", "Dataset reference"),
                    _col("candidate", "Top-1 candidate"),
                ],
            },
            {
                "title": "Mapping decision",
                "rows": [prediction],
                "columns": [
                    _col("decision", "Decision"),
                    _col("similarity", "Cosine", "decimal"),
                    _col("applied_threshold", "Threshold", "threshold"),
                    _col("mapping_margin", "Margin", "decimal"),
                ],
            },
            {
                "title": "Retained candidates",
                "collapsed": True,
                "rows": prediction["candidates"],
                "columns": [
                    _col("rank", "Rank", "integer"),
                    _col("label", "Label"),
                    _col("uri", "URI"),
                    _col("similarity", "Cosine", "decimal"),
                ],
            },
        ]
        reports.append(
            _render(
                f"{case['group']} · {case['id']}",
                tables,
                subtitle=f"Input expression: {prediction['input_symptom']}",
                notes=[
                    "Accepted means the top-1 candidate passed the threshold; it does not establish reference-URI agreement.",
                    "The top-1 candidate and alternatives remain visible after abstention. The margin does not control acceptance.",
                ],
            )
        )
    return "".join(reports)


def result_html(result: dict) -> str:
    """Display fixed-threshold metrics, outcome counts and candidate recall."""
    summary = result["summary"]
    mapping = [dict(summary[g], group=g) for g in GROUPS[:-1]]
    rejection = dict(summary["NO_MATCH"], group="NO_MATCH")
    topk_rows = []
    for group in GROUPS[:-1]:
        row = {"group": group}
        for k in (1, 3, 5):
            item = next(
                r
                for r in result["retrieval_evaluation"]["rows"]
                if r["group"] == group and r["k"] == k
            )
            row.update(
                {
                    f"recall{k}": item["recall_at_k"],
                    f"hits{k}": item["correct_in_top_k"],
                    f"n{k}": item["evaluated_cases"],
                }
            )
        topk_rows.append(row)
    return _render(
        "Fixed-threshold mapping and candidate retrieval",
        [
            {
                "title": "Mapping quality",
                "rows": mapping,
                "columns": [
                    _col("group", "Group"),
                    _col("total", "Cases", "integer"),
                    _rate(
                        "top1_accuracy", "Top-1 accuracy", "correct_top1", "map_cases"
                    ),
                    _rate(
                        "accepted_mapping_precision",
                        "Accepted precision",
                        "correct_accepted",
                        "accepted_evaluated",
                    ),
                    _rate(
                        "correct_mapping_recall",
                        "Correct mapping recall",
                        "correct_accepted",
                        "map_cases",
                    ),
                    _rate("acceptance_rate", "Coverage", "accepted", "total"),
                ],
            },
            {
                "title": "Rejection references",
                "rows": [rejection],
                "columns": [
                    _col("group", "Group"),
                    _col("reject_cases", "Evaluated", "integer"),
                    _col("correct_rejections", "Correctly rejected", "integer"),
                    _rate(
                        "no_match_false_acceptance_rate",
                        "False acceptance",
                        "false_acceptances_on_reject",
                        "reject_cases",
                    ),
                ],
            },
            *([{
                "title": "Expressions written by the extraction model",
                "rows": [llm_outcomes(summary[LLM_GROUP])],
                "columns": LLM_COLUMNS,
            }] if LLM_GROUP in summary else []),
            {
                "title": "Three mapping outcomes",
                "rows": [dict(summary[g], group=g) for g in GROUPS],
                "columns": [
                    _col("group", "Group"),
                    _col("evaluated", "Evaluated", "integer"),
                    _col("correct_accepted", "CA · correct accepted", "integer"),
                    _col("wrong_accepted", "WA · wrong accepted", "integer"),
                    _col("abstained_evaluated", "AB · abstained", "integer"),
                    _rate(
                        "accepted_error_rate",
                        "Risk among accepted",
                        "wrong_accepted",
                        "accepted_evaluated",
                    ),
                ],
            },
            {
                "title": "Is the reference URI among the retained candidates?",
                "rows": topk_rows,
                "columns": [
                    _col("group", "Group"),
                    *[
                        _rate(f"recall{k}", f"Recall@{k}", f"hits{k}", f"n{k}")
                        for k in (1, 3, 5)
                    ],
                ],
            },
            {
                "title": "Reproducibility · decision and catalogue identity",
                "collapsed": True,
                "rows": [
                    {
                        "field": "Fixed policy source",
                        "value": result["decision_policy"]["source"]["kind"],
                    },
                    {"field": "Model revision", "value": result["model_revision"]},
                    {
                        "field": "Dataset file SHA-256",
                        "value": result["test_file_sha256"],
                    },
                    {
                        "field": "Catalogue file SHA-256",
                        "value": result["ontology_file_sha256"],
                    },
                    {
                        "field": "Canonical URI/label SHA-256",
                        "value": result["ontology"]["catalogue_sha256"],
                    },
                    {
                        "field": "Ordered embedding index SHA-256",
                        "value": result["ontology"]["index_sha256"],
                    },
                    {
                        "field": "Encoder and encoding settings",
                        "value": "Recorded in input_encoder and configuration in the JSON export",
                    },
                ],
                "columns": [_col("field", "Record"), _col("value", "Value")],
            },
        ],
        cards=[
            {"label": "Configuration", "value": result["config_name"]},
            {
                "label": "Fixed threshold",
                "value": repr(result["threshold"]),
                "tone": "reference",
            },
            {
                "label": "Candidates retained per expression",
                "value": result["retrieval"]["top_k_retained"],
                "format": "integer",
            },
        ],
        notes=[
            "Percentages include numerator / denominator. An em dash means undefined or unavailable, not zero.",
            "NO_MATCH abstention is a correct rejection. Its accepted predictions are all WA.",
            "Recall@k ignores the acceptance threshold and uses one reference URI per mapping case. If the catalogue has fewer than k concepts, all concepts are considered; insufficient stored evidence is not scored.",
            "These full-dataset results are exploratory. Reference annotations are not independent clinical ground truth.",
        ],
    )


def _policy_label(policy: dict) -> str:
    """Use descriptive display names without changing stored policy identifiers."""
    name = policy["name"]
    if name == "fixed":
        return "Fixed reference"
    if name == "legacy":
        return "Legacy (c=0)"
    if name == "empirical_constraints":
        return "Empirical constraints"
    if name.startswith("cost_sensitive_"):
        primary = " · primary" if name == "cost_sensitive_primary" else ""
        return f"Cost-sensitive (c={policy['cost']:g}){primary}"
    return name


def _policy_rows(analysis: dict, partition: str) -> list[dict]:
    rows = []
    for policy in analysis["policies"]:
        outcome = policy["evaluation"][partition] if policy["evaluation"] else None
        rows.append(
            {
                "policy": _policy_label(policy),
                "status": policy["status"],
                "threshold": policy["threshold"],
                "cost": policy.get("cost"),
                "utility": policy.get("development_macro_utility"),
                "coverage": outcome["pooled"]["coverage"] if outcome else None,
                "precision": outcome["pooled"]["precision"] if outcome else None,
                "risk": outcome["pooled"]["risk"] if outcome else None,
                "no_match_fa": (
                    outcome["groups"]["NO_MATCH"]["no_match_false_acceptance_rate"]
                    if outcome
                    else None
                ),
            }
        )
    return rows


_ORDERING_EXAMPLE = [
    {
        "expression": "Expression 1",
        "top1": 0.95,
        "top2": 0.94,
        "margin": 0.01,
        "similarity_order": "1st",
        "margin_order": "2nd",
    },
    {
        "expression": "Expression 2",
        "top1": 0.91,
        "top2": 0.75,
        "margin": 0.16,
        "similarity_order": "2nd",
        "margin_order": "1st",
    },
]
_ORDERING_DESCRIPTION = (
    "Illustration only, not benchmark measurements. A: order benchmark expressions by top-1 similarity, "
    "largest first. B: order the same expressions by the top-1 minus top-2 margin, largest first. "
    "Similarity puts Expression 1 first; margin puts Expression 2 first. Each expression keeps its original top-1 URI."
)
_AURC_DESCRIPTION = (
    "For each ordering, accept more expressions step by step and measure the fraction of accepted mappings "
    "that are wrong. AURC summarizes the risk across that sequence: a smaller value is better. "
    "Compare the two values within a row. Cases A / B shows the available expression counts for similarity / margin."
)


def _aurc_comparison_rows(analysis: dict, partition: str) -> list[dict]:
    """Pair stored AURCs by group without changing scores or comparing subsets.

    A lower-value label is shown only when both signals cover the complete same
    group. Missing values and partial evidence remain explicit. Similar values
    at the four-decimal display precision are not presented as distinct winners.
    """
    records = {
        (r["group"], r["signal"]): r
        for r in analysis["risk_coverage"]
        if r["partition"] == partition
    }
    rows = []
    for group in (*GROUPS[1:-1], "ALL_NON_EXACT"):
        similarity = records.get((group, "similarity"), {})
        margin = records.get((group, "mapping_margin"), {})
        a, b = similarity.get("aurc"), margin.get("aurc")
        n_a, n_b = similarity.get("eligible_cases", 0), margin.get("eligible_cases", 0)
        complete = (
            n_a == n_b == similarity.get("cases") == margin.get("cases")
            and n_a > 0
            and similarity.get("missing_signal_cases") == 0
            and margin.get("missing_signal_cases") == 0
        )
        if a is None or b is None:
            label = "Not available"
        elif not complete:
            label = "Different available cases"
        elif math.isclose(a, b, rel_tol=0, abs_tol=1e-12):
            label = "Equal"
        elif f"{a:.4f}" == f"{b:.4f}":
            label = "Same at shown precision"
        else:
            label = "Top-1 similarity" if a < b else "Top-1 − top-2 margin"
        rows.append(
            {
                "group": (
                    "All non-EXACT combined" if group == "ALL_NON_EXACT" else group
                ),
                "cases": f"{n_a:,} / {n_b:,}",
                "similarity_aurc": a,
                "margin_aurc": b,
                "lower": [
                    {
                        "label": label,
                        "tone": (
                            "selected"
                            if complete
                            and a != b
                            and label in {"Top-1 similarity", "Top-1 − top-2 margin"}
                            else "neutral"
                        ),
                    }
                ],
            }
        )
    return rows


def _aurc_tables(analysis: dict) -> list[dict]:
    """Explain the two expression orderings and show paired AURCs per partition."""
    tables = [
        {
            "title": "Two ways to order the same expressions",
            "description": _ORDERING_DESCRIPTION,
            "rows": _ORDERING_EXAMPLE,
            "columns": [
                _col("expression", "Illustrative expression"),
                _col("top1", "Top-1 similarity", "decimal", precision=2),
                _col("top2", "Top-2 similarity", "decimal", precision=2),
                _col("margin", "Margin = top-1 − top-2", "decimal", precision=2),
                _col("similarity_order", "Order A · similarity"),
                _col("margin_order", "Order B · margin"),
            ],
        }
    ]
    for partition in ("development", "test"):
        tables.append(
            {
                "title": f"{partition.title()} · Which ordering has lower risk across coverage?",
                "description": _AURC_DESCRIPTION,
                "rows": _aurc_comparison_rows(analysis, partition),
                "columns": [
                    _col("group", "Group"),
                    _col("cases", "Cases · A / B"),
                    _col(
                        "similarity_aurc",
                        "A · Similarity AURC ↓",
                        "decimal",
                        precision=4,
                        help="Sort expressions by top-1 similarity, highest first; lower AURC is better.",
                    ),
                    _col(
                        "margin_aurc",
                        "B · Margin AURC ↓",
                        "decimal",
                        precision=4,
                        help="Sort expressions by top-1 minus top-2 similarity, highest first; lower AURC is better.",
                    ),
                    _col("lower", "Lower observed AURC", "badges"),
                ],
            }
        )
    return tables


def _aurc_section(analysis: dict, *, partition: str = "test") -> dict:
    """Build an AURC figure/table section for the shared report container.

    Embed the image in the HTML, so notebooks and standalone reports do not
    depend on relative image paths. No inference or metric recalculation occurs.
    """
    import base64
    from io import BytesIO
    import matplotlib.pyplot as plt
    from .selective import plot_aurc_comparison

    if partition not in {"development", "test"}:
        raise ValueError("Partition must be development or test.")
    figure = plot_aurc_comparison(analysis, partition=partition)
    try:
        buffer = BytesIO()
        figure.savefig(
            buffer, format="png", dpi=150, bbox_inches="tight", facecolor="white"
        )
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    finally:
        plt.close(figure)
    table = _aurc_tables(analysis)[1 if partition == "development" else 2]
    table["title"] = f"{partition.title()} · Exact AURC values"
    table["description"] = (
        "Blue: order by top-1 similarity. Orange: order by top-1 minus top-2 margin. Smaller AURC is better."
    )
    return {
        "title": f"{partition.title()} · AURC figure and exact values",
        "image_data_url": f"data:image/png;base64,{encoded}",
        "image_alt": f"{partition.title()} AURC by top-1 similarity and top-1 minus top-2 margin; lower is better.",
        "tables": [table],
    }


def aurc_summary_html(analysis: dict, *, partition: str = "test") -> str:
    """Render a standalone AURC summary using one shared report container."""
    return _render("AURC · confidence ordering", [],
                   sections=[_aurc_section(analysis, partition=partition)], eyebrow="NeSy-X · Benchmark 02")


def threshold_policies_html(analysis: dict) -> str:
    """Render policies, group outcomes and AURC figures in one HTML report.

    Development and test remain distinct sections. Stored numerical results
    are displayed unchanged; inference and threshold selection are not rerun.
    """
    tables = [
        {
            "title": "Experimental assumptions · cost and empirical constraints",
            "collapsed": True,
            "rows": [
                {"parameter": k, "value": v} for k, v in analysis["parameters"].items()
            ],
            "columns": [_col("parameter", "Parameter"), _col("value", "Value")],
        }
    ]
    for partition in ("development", "test"):
        tables.append(
            {
                "title": f"{partition.title()} · policy comparison (pooled non-EXACT)",
                "rows": _policy_rows(analysis, partition),
                "columns": [
                    _col("policy", "Policy"),
                    _col("status", "Status"),
                    _col("threshold", "Threshold", "threshold"),
                    _col("cost", "c", "decimal", precision=0),
                    _col("coverage", "Coverage", "percent"),
                    _col("precision", "Precision", "percent"),
                    _col("risk", "Risk", "percent"),
                    _col("no_match_fa", "NO_MATCH FA", "percent"),
                ],
            }
        )
        for group in GROUPS[1:]:
            rows = [
                dict(p["evaluation"][partition]["groups"][group], policy=_policy_label(p))
                for p in analysis["policies"]
                if p["status"] == "selected"
            ]
            tables.append(
                {
                    "title": f"{partition.title()} · {group} · CA / WA / AB",
                    "collapsed": partition == "development",
                    "rows": rows,
                    "columns": [
                        _col("policy", "Policy"),
                        _col("cases", "Cases", "integer"),
                        _col("CA", "CA", "integer"),
                        _col("WA", "WA", "integer"),
                        _col(
                            "AB",
                            "AB / correct rejection" if group == "NO_MATCH" else "AB",
                            "integer",
                        ),
                        _rate("coverage", "Coverage", "accepted", "cases"),
                        _rate("risk", "Risk", "WA", "accepted"),
                        *(
                            []
                            if group == "NO_MATCH"
                            else [
                                _rate("precision", "Precision", "CA", "accepted"),
                                _rate(
                                    "correct_mapping_recall", "Recall", "CA", "cases"
                                ),
                            ]
                        ),
                    ],
                }
            )
    guide = _aurc_tables(analysis)[0]
    guide["collapsed"] = True
    tables.append(guide)
    primary = next((p for p in analysis["policies"] if p["name"] == "cost_sensitive_primary"), None)
    development_aurc = _aurc_section(analysis, partition="development")
    development_aurc["collapsed"] = True
    return _render(
        "Threshold policy comparison",
        tables,
        eyebrow="NeSy-X · Benchmark 02",
        subtitle=f"{analysis['config_name']} · thresholds selected only on development · retrospective exploratory evaluation",
        cards=[
            {
                "label": "Primary assumed cost c",
                "value": analysis["parameters"]["primary_cost"],
            },
            {
                "label": "Primary cost-sensitive threshold",
                "value": repr(primary["threshold"]) if primary else "Legacy c=0",
            },
            {
                "label": "Primary development macro utility",
                "value": primary["development_macro_utility"] if primary else None,
                "format": "decimal",
            },
        ],
        sections=[_aurc_section(analysis, partition="test"), development_aurc],
    )

def threshold_policies_markdown(analysis: dict) -> str:
    """Export policy outcomes and AURC as readable Markdown with explicit scope."""
    from .exports import pct

    lines = [
        "# Threshold policy analysis",
        "",
        f"Configuration: `{analysis['config_name']}`",
        "",
        "Policies were selected on development only. Evaluation is retrospective and exploratory.",
        "",
        f"Parameters: `{analysis['parameters']}`",
        "",
    ]
    for partition in ("development", "test"):
        lines.extend(
            [
                f"## {partition.title()}",
                "",
                "| Policy | Status | Threshold | Coverage | Precision | Risk | NO_MATCH FA |",
                "|---|---|---:|---:|---:|---:|---:|",
            ]
        )
        for row in _policy_rows(analysis, partition):
            threshold = repr(row["threshold"]) if row["threshold"] is not None else "—"
            lines.append(
                f"| {row['policy']} | {row['status']} | {threshold} | {pct(row['coverage'])} | {pct(row['precision'])} | {pct(row['risk'])} | {pct(row['no_match_fa'])} |"
            )
        lines.extend(
            [
                "",
                "| Policy | Group | Cases | CA | WA | AB | Precision | Recall | Risk |",
                "|---|---|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for policy in analysis["policies"]:
            if policy["evaluation"]:
                for group, row in policy["evaluation"][partition]["groups"].items():
                    lines.append(
                        f"| {_policy_label(policy)} | {group} | {row['cases']} | {row['CA']} | {row['WA']} | {row['AB']} | {pct(row['precision'])} | {pct(row['correct_mapping_recall'])} | {pct(row['risk'])} |"
                    )
    lines.extend(
        [
            "",
            "## Two ways to order the same expressions",
            "",
            _ORDERING_DESCRIPTION,
            "",
            "| Expression | Top-1 | Top-2 | Margin | Order A: similarity | Order B: margin |",
            "|---|---:|---:|---:|---|---|",
        ]
    )
    for row in _ORDERING_EXAMPLE:
        lines.append(
            f"| {row['expression']} | {row['top1']:.2f} | {row['top2']:.2f} | {row['margin']:.2f} | {row['similarity_order']} | {row['margin_order']} |"
        )
    for partition in ("test", "development"):
        lines.extend(
            [
                "",
                f"## {partition.title()}: comparing the two orderings",
                "",
                _AURC_DESCRIPTION,
                "",
                f"![{partition.title()} AURC comparison: lower is better](aurc-comparison-{partition}.png)",
                "",
                "| Group | Cases A / B | A: similarity AURC ↓ | B: margin AURC ↓ | Lower observed AURC |",
                "|---|---|---:|---:|---|",
            ]
        )
        for row in _aurc_comparison_rows(analysis, partition):
            a = (
                "—"
                if row["similarity_aurc"] is None
                else f"{row['similarity_aurc']:.4f}"
            )
            b = "—" if row["margin_aurc"] is None else f"{row['margin_aurc']:.4f}"
            lines.append(
                f"| {row['group']} | {row['cases']} | {a} | {b} | {row['lower'][0]['label']} |"
            )
    lines.append("")
    return "\n".join(lines)
