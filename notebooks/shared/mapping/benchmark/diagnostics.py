"""Descriptive acceptance/error curves; reuse a recorded development-selected policy."""

import csv
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .. import benchmark as bench

GROUPS = ("ALL_NON_EXACT", "SYNONYM", "PARAPHRASE", "TYPO", "NO_MATCH")
DEFINITIONS = {
    "acceptance_rate": "accepted / cases; the selective-prediction coverage, not disease-profile coverage",
    "accepted_error_rate": "wrong_accepted / accepted; null when no examples are accepted",
    "accepted_precision": "correct_accepted / accepted; null when no examples are accepted",
    "wrong_accepted": "accepted wrong reference URI, including every accepted NO_MATCH example",
    "no_match_false_acceptance_rate": "accepted NO_MATCH / all NO_MATCH; different denominator from accepted_error_rate",
}
NOTES = [
    "Development curves are descriptive. They do not select a new threshold or change the recorded selection objective.",
    "ALL_NON_EXACT pools the four evaluated groups, includes NO_MATCH, and is dominated by TYPO. Inspect groups separately.",
    "EXACT and pending references are excluded. References measure URI agreement, not independently established clinical correctness.",
    "An empty accepted set has undefined precision and risk, not perfect precision or zero risk.",
    "Any accepted NO_MATCH prediction is wrong, so its accepted error rate is 100% whenever acceptance is nonzero. Its false acceptance rate is plotted separately.",
    "Curve points are observed finite-sample rates without confidence bounds or clinical error guarantees. Very small accepted counts can look deceptively precise.",
    "Test results compare only the source run's fixed threshold and the recorded development-selected threshold. Do not retune using this comparison.",
    "The dataset and its results have already been inspected; this remains retrospective exploratory evaluation.",
]


def threshold_rows(cases, predictions, thresholds):
    """Count complete tied-score blocks under inclusive >= acceptance."""
    if not cases or len(cases) != len(predictions):
        raise ValueError("Cases and predictions must be non-empty and aligned.")
    if len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Diagnostic case IDs must be unique.")
    for case, prediction in zip(cases, predictions, strict=True):
        if case["group"] not in GROUPS[1:] or case["annotation_status"] not in bench.SCORED:
            raise ValueError("Diagnostics require scored non-EXACT references.")
        if case["input_text"] != prediction["input_symptom"]:
            raise ValueError("Prediction order or input expression does not match.")
        if case["expected_action"] not in ("map", "reject"):
            raise ValueError("A scored map or reject reference is required.")
        if (case["group"] == "NO_MATCH") != (case["expected_action"] == "reject"):
            raise ValueError("NO_MATCH must contain rejection references only.")
    scores = np.asarray([p["similarity"] for p in predictions], dtype=float)
    if not np.isfinite(scores).all():
        raise ValueError("Diagnostic similarity scores must be finite.")
    correct = np.asarray([
        c["expected_action"] == "map" and p["mapped_uri"] == c["expected_uri"]
        for c, p in zip(cases, predictions, strict=True)
    ])
    masks = {g: np.asarray([g == "ALL_NON_EXACT" or c["group"] == g for c in cases]) for g in GROUPS}
    rows = []
    for threshold in sorted(set(thresholds)):
        bench.validate_threshold(threshold)
        accepted = scores >= threshold
        for group, mask in masks.items():
            total = int(mask.sum())
            accepted_count = int((accepted & mask).sum())
            correct_count = int((accepted & correct & mask).sum())
            wrong_count = accepted_count - correct_count
            rows.append({
                "threshold": float(threshold), "group": group, "cases": total,
                "accepted": accepted_count, "rejected": total - accepted_count,
                "correct_accepted": correct_count, "wrong_accepted": wrong_count,
                "acceptance_rate": bench.ratio(accepted_count, total),
                "accepted_precision": bench.ratio(correct_count, accepted_count),
                "accepted_error_rate": bench.ratio(wrong_count, accepted_count),
            })
    return rows


def build_diagnostics(result, cases, predictions, split, analysis, *, display_thresholds=(0.85, 0.90, 0.95)):
    """Describe a fixed reference and an already selected primary policy.

    Multi-policy analyses use the primary cost (the legacy policy at c=0). Single-policy
    analyses remain readable. The selected cutoff and criterion are taken from
    the supplied, source-linked analysis; display checkpoints never select or
    change a policy. New reports identify the policy and analysis fingerprint.
    """
    bench.validate_split(split, cases, result["test_file_sha256"])
    for key in ("source_run_id", "config_name", "test_file_sha256", "ontology_file_sha256"):
        expected = result["run_id"] if key == "source_run_id" else result[key]
        if analysis[key] != expected:
            raise ValueError("Threshold analysis does not match the source run.")
    if analysis["split_sha256"] != bench.json_hash(split):
        raise ValueError("Threshold analysis must use the current split.")
    if analysis.get("analysis_id") == "semantic-mapping-threshold-policies-v1":
        from .selective import CRITERION_ID

        if analysis["selection"]["partition"] != "development":
            raise ValueError("Threshold policies must be selected on development examples.")
        primary_name = "legacy" if analysis["parameters"]["primary_cost"] == 0 else "cost_sensitive_primary"
        primary = [p for p in analysis["policies"] if p["name"] == primary_name]
        if len(primary) != 1 or primary[0]["status"] != "selected":
            raise ValueError("Exactly one selected primary cost-sensitive policy is required.")
        policy = primary[0]
        if policy["criterion_id"] != CRITERION_ID or policy["cost"] != analysis["parameters"]["primary_cost"]:
            raise ValueError("Primary policy does not match the recorded selection assumptions.")
        selected = policy["threshold"]
        criterion = policy["criterion_id"]
        policy_name = policy["name"]
        policy_label = f"Primary cost-sensitive (c={policy['cost']:g})"
    else:
        if analysis.get("selection_criterion") != bench.CRITERION:
            raise ValueError("Unsupported legacy threshold-selection criterion.")
        selected = analysis["selected_threshold"]
        criterion = analysis["selection_criterion"]
        policy_name = "legacy"
        policy_label = "Legacy development-selected"
    if len(cases) != len(predictions):
        raise ValueError("Every case must have exactly one aligned prediction.")
    fixed = result["threshold"]
    for threshold in (*display_thresholds, fixed, selected):
        bench.validate_threshold(threshold)
    parts = {}
    for part in ("development", "test"):
        values = [(c, p) for c, p in zip(cases, predictions, strict=True) if split["assignments"][c["id"]] == part]
        if not values:
            raise ValueError(f"The {part} partition must be non-empty.")
        parts[part] = ([v[0] for v in values], [v[1] for v in values])
    # Candidate cutoffs depend on development only. Display levels are explicit,
    # descriptive checkpoints and never participate in threshold selection.
    development_scores = [float(p["similarity"]) for p in parts["development"][1]]
    cutoffs = {-1.0, 1.0, fixed, selected, *display_thresholds}
    cutoffs.update(math.nextafter(s, math.inf) for s in development_scores if -1 <= math.nextafter(s, math.inf) <= 1)
    curves = threshold_rows(*parts["development"], cutoffs)
    shown = set((*display_thresholds, fixed, selected))
    comparison = []
    for part, values in parts.items():
        for name, threshold in (("fixed", fixed), ("development_selected", selected)):
            comparison.extend({"partition": part, "policy": name, **r} for r in threshold_rows(*values, [threshold]))
    return {
        "schema_version": "1.1", "diagnostic_id": "semantic-mapping-acceptance-error-v1",
        "config_name": result["config_name"], "source_run_id": result["run_id"],
        "test_file_sha256": result["test_file_sha256"], "ontology_file_sha256": result["ontology_file_sha256"],
        "split_sha256": bench.json_hash(split), "evaluation_status": split["status"],
        "fixed_threshold": fixed, "selected_threshold": selected,
        "selection_criterion": criterion,
        "selected_policy_name": policy_name, "selected_policy_label": policy_label,
        "source_analysis_sha256": bench.json_hash(analysis),
        "display_thresholds": sorted(shown), "threshold_operator": ">=",
        "definitions": DEFINITIONS, "notes": NOTES,
        "development_score_range": [min(development_scores), max(development_scores)],
        "development_curve": curves,
        "development_checkpoints": [r for r in curves if r["threshold"] in shown],
        "fixed_policy_comparison": comparison,
    }


def metric_table(rows):
    lines = [
        "| Threshold | Group | Accepted / cases | Correct accepted | Wrong accepted | Acceptance rate | Error among accepted |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(f"| {r['threshold']:.6f} | {r['group']} | {r['accepted']} / {r['cases']} | {r['correct_accepted']} | {r['wrong_accepted']} | {bench.pct(r['acceptance_rate'])} | {bench.pct(r['accepted_error_rate'])} |")
    return "\n".join(lines)


def development_table_html(report: dict) -> str:
    """Preserve the existing development-report entry point using shared styling."""
    from .threshold_report import development_table_html as render

    return render(report)



def report_markdown(report):
    lines = ["# Acceptance and error across thresholds", "", f"**Configuration:** `{report['config_name']}`  ",
             f"**Source run:** `{report['source_run_id']}`  ", f"**Fixed threshold:** `{report['fixed_threshold']!r}`  ",
             f"**Selected policy:** {report.get('selected_policy_label', 'Development-selected')}  ", f"**Selected threshold:** {report['selected_threshold']!r}", "",
             "## Definitions", ""]
    lines.extend(f"- **{name}:** {definition}." for name, definition in DEFINITIONS.items())
    lines.extend(["", "## Development checkpoints", "", metric_table(report["development_checkpoints"]), "",
                  "## Development curves", "", "![Development acceptance and error curves](development-threshold-diagnostics.png)", "",
                  "Only the score-varying threshold range and the displayed checkpoints are shown in threshold plots. The complete sweep, including boundary cutoffs, is exported in JSON and CSV. Missing risk at zero acceptance is not plotted as zero.", "",
                  "## Retrospective test: two fixed policies", ""])
    for policy in ("fixed", "development_selected"):
        lines.extend([f"### {policy}", "", metric_table([r for r in report["fixed_policy_comparison"] if r["partition"] == "test" and r["policy"] == policy]), ""])
    lines.extend(["## Interpretation", "", *(f"- {note}" for note in NOTES), "",
                  "## Methodological context", "",
                  "- [El-Yaniv and Wiener (2010): selective classification and the risk-coverage trade-off](https://www.jmlr.org/papers/v11/el-yaniv10a.html)",
                  "- [Geifman and El-Yaniv (2017): Selective Classification for Deep Neural Networks](https://arxiv.org/abs/1705.08500)", "",
                  "These references motivate descriptive risk-coverage analysis. This implementation does not implement their statistical risk guarantees.", ""])
    return "\n".join(lines)


def plot_diagnostics(report):
    """Produce a static, exportable development-only figure with raw rates."""
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    fig, axes = plt.subplots(2, 2, figsize=(12, 8.5), layout="constrained")
    colors = {"ALL_NON_EXACT": "#222222", "SYNONYM": "#0072B2", "PARAPHRASE": "#D55E00", "TYPO": "#009E73"}
    handles = []
    for group, color in colors.items():
        rows = [r for r in report["development_curve"] if r["group"] == group]
        label = "All non-EXACT (pooled)" if group == "ALL_NON_EXACT" else group
        style = "--" if group == "ALL_NON_EXACT" else "-"
        x = [r["threshold"] for r in rows]
        h, = axes[0, 0].step(x, [r["acceptance_rate"] for r in rows], where="post", label=label, color=color, linestyle=style)
        handles.append(h)
        axes[0, 1].step(x, [np.nan if r["accepted_error_rate"] is None else r["accepted_error_rate"] for r in rows], where="post", color=color, linestyle=style)
        risk_rows = sorted((r for r in rows if r["accepted_error_rate"] is not None), key=lambda r: r["acceptance_rate"])
        axes[1, 0].plot([r["acceptance_rate"] for r in risk_rows], [r["accepted_error_rate"] for r in risk_rows], color=color, linestyle=style, marker=".", markersize=2, linewidth=1)
        for policy, marker in (("fixed", "o"), ("development_selected", "s")):
            point = next(r for r in report["fixed_policy_comparison"] if r["partition"] == "development" and r["policy"] == policy and r["group"] == group)
            if point["accepted_error_rate"] is not None:
                axes[1, 0].plot(point["acceptance_rate"], point["accepted_error_rate"], marker=marker, color=color, markersize=6, linestyle="none")
    rejection_rows = [r for r in report["development_curve"] if r["group"] == "NO_MATCH"]
    axes[1, 1].step([r["threshold"] for r in rejection_rows], [r["acceptance_rate"] for r in rejection_rows], where="post", color="#222222")
    axes[0, 0].set(title="How many inputs are accepted?", ylabel="Accepted / all inputs")
    axes[0, 1].set(title="How often are accepted mappings wrong?", ylabel="Wrong accepted / accepted")
    axes[1, 0].set(title="Risk versus acceptance", xlabel="Accepted / all inputs (coverage)", ylabel="Wrong accepted / accepted (risk)", xlim=(0, 1))
    axes[1, 0].xaxis.set_major_formatter(PercentFormatter(1))
    axes[1, 1].set(title="NO_MATCH: how often is rejection missed?", ylabel="Accepted NO_MATCH / all NO_MATCH")
    low = min(report["development_score_range"][0], *report["display_thresholds"])
    high = min(1.0, max(report["development_score_range"][1], *report["display_thresholds"]) + 0.005)
    for ax in (axes[0, 0], axes[0, 1], axes[1, 1]):
        ax.set(xlabel="Cosine acceptance threshold", xlim=(max(-1, low - 0.005), high))
        ax.axvline(report["fixed_threshold"], color="#666666", linestyle=":", linewidth=1.2)
        ax.axvline(report["selected_threshold"], color="#666666", linestyle="-.", linewidth=1.2)
    for ax in axes.flat:
        ax.set_ylim(-0.025, 1.025)
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.grid(alpha=0.18)
    fig.legend(handles=handles, loc="outside lower center", ncol=4, frameon=False)
    fig.suptitle(f"Development diagnostics: {report['config_name']}\nDotted line / circle: fixed; dash-dot line / square: {report.get('selected_policy_label', 'Development-selected')}", fontsize=12)
    return fig


def save_diagnostics(source_path, report, figure):
    """Save separate provenance-linked artifacts without modifying model runs."""
    source_path = Path(source_path)
    result = bench.read_json(source_path)
    if result["run_id"] != report["source_run_id"] or result["config_name"] != report["config_name"]:
        raise ValueError("Diagnostic report belongs to a different source run.")
    for key in ("test_file_sha256", "ontology_file_sha256"):
        if result[key] != report[key]:
            raise ValueError("Diagnostic input fingerprints do not match the source run.")
    folder = source_path.parent / "threshold-diagnostics" / bench.export_id()
    folder.mkdir(parents=True, exist_ok=False)
    output = {**report, "source_run_sha256": bench.sha256_bytes(source_path.read_bytes()),
              "created_at": datetime.now(timezone.utc).isoformat(),
              "implementation_sha256": bench.implementation_hashes()}
    bench.write_json(folder / "threshold-diagnostics.json", output)
    for name, rows in (("development-curve", report["development_curve"]), ("fixed-policy-comparison", report["fixed_policy_comparison"])):
        with (folder / f"{name}.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    figure.savefig(folder / "development-threshold-diagnostics.png", dpi=180)
    figure.savefig(folder / "development-threshold-diagnostics.svg")
    (folder / "results.md").write_text(report_markdown(report), encoding="utf-8")
    from .threshold_report import development_table_html, test_comparison_html
    html = ('<!doctype html><html lang="en"><meta charset="utf-8">'
            '<title>Threshold diagnostics</title><body>'
            + development_table_html(report) + test_comparison_html(report)
            + '<img src="development-threshold-diagnostics.png" '
              'alt="Development acceptance and error curves" style="max-width:100%">'
            + '</body></html>')
    (folder / "results.html").write_text(html, encoding="utf-8")
    return folder
