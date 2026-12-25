"""Scientific tables and descriptive figures for semantic-mapping comparisons."""

import csv
from html import escape

from . import exports as bench
from .exports import llm_outcomes

FIXED = "fixed_threshold_test_partition"
SELECTED = "development_selected_threshold_test_partition"
FULL = "fixed_threshold_full_dataset"
GROUPS = ("SYNONYM", "PARAPHRASE", "TYPO")
LABELS = {"e5-large-baseline": "E5 · raw", "e5-large-query": "E5 · query", "minilm": "MiniLM", "pubmedbert": "PubMedBERT", "sapbert-xlmr-cls": "SapBERT · XLM-R (CLS)", "harrier-0-6b": "Harrier · 0.6B"}
METRICS = (
    ("accepted_mapping_precision", "Accepted precision", "correct accepted / all accepted; higher is better"),
    ("correct_mapping_recall", "Correct mapping recall", "correct accepted / reference mappings; higher is better"),
    ("acceptance_rate", "Coverage", "accepted / all cases; an operating-point measure, not accuracy"),
    ("accepted_error_rate", "Selective risk", "wrong accepted / all accepted; lower is better"),
)

CSS = """
.nesy-report {color:#222;background:#fff;font:14px/1.5 Arial,Helvetica,'Liberation Sans',sans-serif;max-width:1120px;padding:20px 24px;margin:8px 0;box-sizing:border-box}
.nesy-report * {box-sizing:border-box}
.nesy-report h1 {font-size:21px;font-weight:700;line-height:1.3;margin:2px 0 8px;color:#222}
.nesy-report h2 {font-size:17px;font-weight:700;margin:28px 0 8px;border:0;color:#222}
.nesy-report h3 {font-size:15px;font-weight:700;margin:0 0 4px;color:#222}
.nesy-report p {margin:6px 0 12px}
.nesy-report .eyebrow {font-size:13px;color:#1f5c7a}
.nesy-report .muted {color:#5f6468;font-size:13px}
.nesy-report .context {padding:10px 0;border-top:1px solid #c9cdd1;border-bottom:1px solid #c9cdd1;margin:18px 0}
.nesy-report .table-wrap {overflow-x:auto;margin:12px 0 20px}
.nesy-report table {border-collapse:collapse;width:100%;font-size:13px;background:#fff;color:#222;border:0;border-top:1px solid #222;border-bottom:1px solid #222}
.nesy-report caption {text-align:left;font-weight:700;color:#222;margin:0 0 5px;caption-side:top}
.nesy-report th,.nesy-report td {padding:6px 12px;text-align:right;vertical-align:middle;border:0;white-space:nowrap;font-variant-numeric:tabular-nums}
.nesy-report th {border-bottom:1px solid #222;background:none;font-weight:700}
.nesy-report th:first-child,.nesy-report td:first-child {text-align:left}
.nesy-report tbody tr,.nesy-report tbody tr:nth-child(even) {background:none}
.nesy-report .count {font-size:12px;color:#5f6468}
.nesy-report .matrix-grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(430px,1fr));gap:0 24px}
.nesy-report details {border-top:1px solid #c9cdd1;padding:14px 0;margin-top:12px}
.nesy-report summary {font-size:14px;font-weight:700;cursor:pointer}
.nesy-report code {background:none;color:#222;font-size:12px;overflow-wrap:anywhere;white-space:normal}
.nesy-report .provenance td {white-space:normal;overflow-wrap:anywhere;vertical-align:top;text-align:left}
.nesy-report .footnote {border-top:1px solid #c9cdd1;padding-top:12px;margin-top:22px;font-size:12.5px;color:#5f6468}
@media(max-width:650px) {.nesy-report {padding:16px}.nesy-report .matrix-grid {grid-template-columns:1fr}}
@media print {.nesy-report {padding:0;max-width:none}.nesy-report details>* {display:block}.nesy-report .table-wrap {break-inside:avoid}.nesy-report {font-size:10pt}}
"""


def _models(comparison):
    return list(dict.fromkeys(r["configuration"] for r in comparison[FULL]))


def _lookup(rows):
    return {(r["configuration"], r["group"]): r for r in rows}


def _rate(value):
    return "—" if value is None else f"{100 * value:.2f}"


def _counts(row, metric):
    fields = {
        "top1_accuracy": ("correct_top1", "map_cases"),
        "accepted_mapping_precision": ("correct_accepted", "accepted_evaluated"),
        "correct_mapping_recall": ("correct_accepted", "map_cases"),
        "acceptance_rate": ("accepted", "total"),
        "accepted_error_rate": ("wrong_accepted", "accepted_evaluated"),
        "no_match_false_acceptance_rate": ("false_acceptances_on_reject", "reject_cases"),
    }
    numerator, denominator = fields[metric]
    return row[numerator], row[denominator]


def _cell(row, metric, *, html=False):
    if row is None:
        return "—"
    value = _rate(row[metric])
    a, b = _counts(row, metric)
    if html:
        return f'<span class="rate">{value}</span><br><span class="count">{a:,} / {b:,}</span>'
    return f"{value} ({a}/{b})"


def _table(headers, rows, caption, *, html=False):
    if html:
        head = "".join(f'<th scope="col">{h}</th>' for h in headers)
        body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
        return f'<div class="table-wrap"><table><caption>{escape(caption)}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    clean = lambda v: str(v).replace("|", "\\|").replace("\n", " ")
    lines = [f"**{caption}**", "", "| " + " | ".join(map(clean, headers)) + " |", "|:---|" + "---:|" * (len(headers) - 1)]
    lines.extend("| " + " | ".join(map(clean, row)) + " |" for row in rows)
    return "\n".join(lines) + "\n\n"


def _matrix(comparison, key, metric, title, *, html=False, groups=GROUPS):
    rows = comparison[key]
    lookup = _lookup(rows)
    headers = ["Configuration"]
    for group in groups:
        counts = {r["total"] for r in rows if r["group"] == group}
        if len(counts) > 1:
            raise ValueError("Cannot compare groups with different case counts.")
        n = next(iter(counts), None)
        suffix = (f'<br><span class="count">n={n:,}</span>' if html else f" · n={n:,}") if n is not None else ""
        headers.append(group + suffix)
    body = []
    for name in _models(comparison):
        label = escape(LABELS.get(name, name)) if html else LABELS.get(name, name)
        body.append([label, *[_cell(lookup.get((name, g)), metric, html=html) for g in groups]])
    return _table(headers, body, title + " (%)", html=html)


def _llm_expressions(comparison, *, html=False):
    """Outcomes for the expressions written by the extraction model, at both thresholds."""
    rows = []
    for r in comparison["llm_expressions"]:
        name = LABELS.get(r["configuration"], r["configuration"])
        rows.append([escape(name) if html else name, f"{r['policy']} · {r['threshold']:.3f}", *map(str, llm_outcomes(r).values())])
    return _table(["Configuration", "Threshold", "With a symptom", "Mapped correctly", "Mapped wrongly", "Abstained",
                   "Without a symptom", "Correctly rejected"], rows, "LLM — expressions written by the extraction model", html=html)


def _rejection(comparison, key, *, html=False):
    lookup = _lookup(comparison[key])
    rows = []
    for name in _models(comparison):
        r = lookup.get((name, "NO_MATCH"))
        label = escape(LABELS.get(name, name)) if html else LABELS.get(name, name)
        rows.append([label, str(r["reject_cases"]) if r else "—", str(r["correct_rejections"]) if r else "—", str(r["false_acceptances_on_reject"]) if r else "—", _cell(r, "no_match_false_acceptance_rate", html=html)])
    return _table(["Configuration", "Cases", "Rejected correctly", "Accepted incorrectly", "False acceptance (%) ↓"], rows, "NO_MATCH — rejection performance", html=html)


def _selected_label(comparison):
    return comparison.get("selected_policy", {}).get("label", "Development-selected threshold")


def _overview(comparison, *, html=False):
    rows = []
    for item in comparison.get("configurations", []):
        name = item["configuration"]
        selected = item.get("selected_threshold")
        status = item.get("policy_status", "selected" if selected is not None else "missing_analysis")
        labels = {"selected": "Selected", "missing_analysis": "Missing analysis",
                  "missing_policy": "Policy not exported", "infeasible": "Infeasible"}
        values = [LABELS.get(name, name), name, f"{item['fixed_threshold']:.6f}",
                  f"{selected:.6f}" if selected is not None else "—", labels[status]]
        rows.append([escape(v) for v in values] if html else values)
    return _table(["Display name", "Configuration ID", "Fixed τ", "Selected τ", "Policy status"],
                  rows, "Recorded thresholds · " + _selected_label(comparison), html=html)


def _outcomes(comparison, *, html=False):
    rows = []
    for key, label in ((FIXED, "Fixed"), (SELECTED, _selected_label(comparison))):
        for row in comparison[key]:
            values = [LABELS.get(row["configuration"], row["configuration"]), row["group"], label,
                      str(row["evaluated"]), str(row["correct_accepted"]), str(row["wrong_accepted"]),
                      str(row["abstained_evaluated"])]
            rows.append([escape(v) for v in values] if html else values)
    return _table(["Configuration", "Group", "Policy", "Cases", "CA", "WA", "AB"], rows,
                  "Test decision counts · NO_MATCH AB is correct rejection", html=html)


def _ranking_tables(comparison, *, html=False):
    parts = []
    for group in GROUPS:
        rows = []
        for name in _models(comparison):
            lookup = {r["k"]: r for r in comparison.get("retrieval_test_partition", [])
                      if r["configuration"] == name and r["group"] == group}
            values = []
            for k in (1, 3, 5):
                r = lookup.get(k)
                values.append(f"{_rate(r['recall_at_k'])} ({r['correct_in_top_k']}/{r['evaluated_cases']})" if r else "—")
            rows.append([escape(LABELS.get(name, name)) if html else LABELS.get(name, name), *values])
        parts.append(_table(["Configuration", "Recall@1 (%)", "Recall@3 (%)", "Recall@5 (%)"], rows,
                            f"{group} · retained-candidate retrieval on common cases", html=html))
    for group in (*GROUPS, "ALL_NON_EXACT"):
        rows = []
        for name in _models(comparison):
            lookup = {r["signal"]: r for r in comparison.get("aurc_test_partition", [])
                      if r["configuration"] == name and r["group"] == group}
            a, b = lookup.get("similarity"), lookup.get("mapping_margin")
            if a is None or b is None:
                continue
            rows.append([escape(LABELS.get(name, name)) if html else LABELS.get(name, name),
                         f"{a['eligible_cases']} / {a['total_cases']}",
                         "—" if a["aurc"] is None else f"{a['aurc']:.4f}",
                         "—" if b["aurc"] is None else f"{b['aurc']:.4f}"])
        parts.append(_table(["Configuration", "Common / all cases", "Top-1 similarity AURC ↓", "Top-1 − top-2 margin AURC ↓"],
                            rows, f"{group} · paired confidence ordering", html=html))
    return "".join(parts)


def _policy(comparison, key, *, html=False):
    if not comparison[key]:
        return "<p>No selected threshold is available. Check the policy-status table for missing or infeasible analyses.</p>" if html else "No selected threshold is available; inspect the policy-status table.\n\n"
    parts = [_matrix(comparison, key, metric, title, html=html) for metric, title, _ in METRICS]
    if html:
        return '<div class="matrix-grid">' + "".join(parts) + "</div>" + _rejection(comparison, key, html=True)
    return "".join(parts) + _rejection(comparison, key)


def comparison_html(comparison):
    """Return a self-contained notebook report; percentages retain raw counts."""
    if FIXED not in comparison:
        raise ValueError("Regenerate the comparison to include fixed-threshold test metrics.")
    counts = {r["group"]: r["total"] for r in comparison[FIXED]}
    n = sum(counts.values())
    missing = comparison["configurations_missing_threshold_analysis"]
    text = f'<style>{CSS}</style><article class="nesy-report"><div class="eyebrow">NeSy-X · Benchmark 03</div><h1>Configuration comparison</h1><p>Reference-URI agreement and threshold-dependent acceptance.</p><div class="context"><b>Shared retrospective test partition · {n:,} expressions</b><br>Both threshold policies use the same cases and ontology. Selected thresholds were chosen on development data. EXACT controls are reported separately.</div>'
    text += '<p><b>Compared selected policy:</b> ' + escape(_selected_label(comparison)) + '</p>'
    text += _overview(comparison, html=True)
    text += '<p class="muted">Thresholds are rounded to six decimals here; scoring and machine-readable exports retain full precision. Display names are defined by the configuration IDs above.</p>'
    if missing:
        text += '<p><b>Missing development analyses:</b> ' + escape(", ".join(missing)) + '. Missing cells are shown as —.</p>'
    text += '<h2>1. Candidate retrieval</h2><p class="muted">Top-1 accuracy is independent of the acceptance threshold. Higher is better.</p>'
    text += _matrix(comparison, FIXED, "top1_accuracy", "Top-1 accuracy", html=True)
    text += '<h2>2. Acceptance and rejection</h2><p class="muted">Each metric cell shows percentage above numerator / denominator. Precision has a different denominator from recall. Undefined rates are —. Acceptance rate has no preferred direction.</p>'
    text += '<details open><summary>' + escape(_selected_label(comparison)) + ' · shared test partition</summary>' + _policy(comparison, SELECTED, html=True) + '</details>'
    text += '<details><summary>Fixed thresholds · same test partition</summary>' + _policy(comparison, FIXED, html=True) + '</details>'
    text += '<details><summary>Decision outcomes · CA / WA / AB</summary>' + _outcomes(comparison, html=True) + '</details>'
    if comparison.get('retrieval_test_partition'):
        text += '<details><summary>Top-k retrieval and paired AURC</summary><p>Each retrieval cutoff uses common eligible cases across configurations. AURC uses cases with both signals available in every configuration; excluded counts remain explicit. AURC is a decimal area, not an error percentage at a selected threshold. Lower is better. The pooled AURC includes NO_MATCH and depends on group sizes.</p>' + _ranking_tables(comparison, html=True) + '</details>'
    if comparison.get("llm_expressions"):
        text += '<h2>3. Expressions written by the extraction model</h2><p class="muted">The input that mapping receives in the pipeline. These expressions were not used for choosing the thresholds.</p>' + _llm_expressions(comparison, html=True)
    text += f'<h2>{4 if comparison.get("llm_expressions") else 3}. Ontology-label controls</h2><p class="muted">EXACT uses the source fixed threshold. Self-retrieval is an implementation control, not independent clinical validation.</p>'
    text += _matrix(comparison, FULL, "correct_mapping_recall", "EXACT correct mapping recall", html=True, groups=("EXACT",))
    text += '<details><summary>Appendix · fixed thresholds on the full exploratory dataset</summary><p>This appendix includes development examples. Compare policies using the shared test tables above.</p>'
    text += _matrix(comparison, FULL, "top1_accuracy", "Top-1 accuracy", html=True) + _policy(comparison, FULL, html=True) + '</details>'
    text += '<details><summary>Metric definitions and reproducibility</summary><ul><li>Top-1 accuracy = correct best URI / reference mappings.</li>'
    text += "".join(f'<li>{escape(title)} = {escape(definition)}.</li>' for _, title, definition in METRICS)
    text += '<li>NO_MATCH false acceptance = accepted rejection examples / all rejection examples; lower is better.</li></ul>'
    provenance = []
    for m in comparison.get("configurations", []):
        provenance.append([escape(m["configuration"]), escape(m["model"]), '<code>' + escape(m["model_revision"]) + '</code>', '<code>' + escape(m["run_id"]) + '</code>'])
    text += '<div class="provenance">' + _table(["Configuration", "Model", "Revision", "Run"], provenance, "Source runs", html=True) + '</div>'
    if comparison.get('selected_policy'):
        import json
        text += '<p><b>Shared selection assumptions:</b></p><pre style="white-space:pre-wrap">' + escape(json.dumps(comparison['selected_policy']['selection_signature'], ensure_ascii=False, indent=2)) + '</pre>'
        evidence = [[escape(m['configuration']), '<code>' + escape(m.get('threshold_analysis') or '—') + '</code>', '<code>' + escape(m.get('threshold_analysis_sha256') or '—') + '</code>'] for m in comparison['configurations']]
        text += '<div class="provenance">' + _table(['Configuration', 'Threshold analysis', 'Analysis SHA-256'], evidence, 'Selection provenance', html=True) + '</div>'
    for key in ("test_file_sha256", "ontology_file_sha256", "split_sha256"):
        text += f'<p class="muted">{escape(key)}: <code>{escape(comparison[key])}</code></p>'
    text += '</details><p class="footnote">Descriptive point estimates from synthetic and ontology-derived references. No confidence intervals or significance tests are estimated here. Related examples are grouped in the split, but this already inspected dataset remains retrospective and exploratory. Unequal group sizes are shown explicitly; no pooled leaderboard score is used.</p></article>'
    return text


def comparison_markdown(comparison):
    text = "# Semantic mapping configuration comparison\n\nBoth threshold policies below use the same retrospective test partition. Thresholds are selected on development data only. All rates are percentages, followed by numerator/denominator. Undefined values are —.\n\n"
    text += _overview(comparison)
    text += "## Candidate retrieval — shared test partition\n\n" + _matrix(comparison, FIXED, "top1_accuracy", "Top-1 accuracy")
    for key, title in ((SELECTED, _selected_label(comparison)), (FIXED, "Fixed thresholds")):
        text += f"## {title} — shared test partition\n\n" + _policy(comparison, key)
    text += "## Decision outcomes\n\n" + _outcomes(comparison)
    if comparison.get("retrieval_test_partition"):
        text += "## Top-k retrieval and paired AURC\n\nCommon eligible test cases across configurations. AURC uses the same examples for both signals; it is not a single-threshold error percentage.\n\n" + _ranking_tables(comparison)
    if comparison.get("llm_expressions"):
        text += "## Expressions written by the extraction model\n\nThe input that mapping receives in the pipeline; not used for choosing the thresholds.\n\n" + _llm_expressions(comparison)
    text += "## EXACT controls — source fixed thresholds\n\n" + _matrix(comparison, FULL, "correct_mapping_recall", "Correct mapping recall", groups=("EXACT",))
    text += "## Appendix — fixed thresholds, full exploratory dataset\n\nIncludes development cases. Use the shared test tables above to compare threshold policies.\n\n"
    text += _matrix(comparison, FULL, "top1_accuracy", "Top-1 accuracy") + _policy(comparison, FULL)
    text += "## Metric definitions\n\n- Top-1 accuracy: correct best URI / reference mappings; independent of threshold.\n"
    text += "".join(f"- {title}: {definition}.\n" for _, title, definition in METRICS)
    text += "- NO_MATCH false acceptance: accepted rejection examples / all rejection examples; lower is better.\n\nThresholds shown to six decimals; JSON and CSV retain full precision. Counts and case membership are unchanged. Point estimates only; no confidence intervals, significance tests, or clinical validation.\n\n" + comparison["note"] + "\n"
    if comparison["configurations_missing_threshold_analysis"]:
        text += "\nMissing analyses: " + ", ".join(comparison["configurations_missing_threshold_analysis"]) + ".\n"
    text += "\n## Reproducibility\n\n"
    for item in comparison.get("configurations", []):
        text += f"- {item['configuration']} policy status: {item.get('policy_status', 'legacy')}; analysis: `{item.get('threshold_analysis')}`; SHA-256: `{item.get('threshold_analysis_sha256')}`\n"
    for source in comparison["source_runs"]:
        text += f"- Source run: `{source}`\n"
    for key in ("test_file_sha256", "ontology_file_sha256", "split_sha256"):
        text += f"- {key}: `{comparison[key]}`\n"
    return text


PLOT_POLICIES = (
    (FIXED, "Fixed threshold", "#0072B2", "o", -0.14),
    (SELECTED, "Development-selected threshold", "#D55E00", "D", 0.14),
)


def _plot_policy_panel(ax, comparison, group, metric, *, show_counts=False):
    """Draw both policies in configuration order; missing rates remain absent."""
    names = _models(comparison)
    for key, label, color, marker, offset in PLOT_POLICIES:
        lookup = _lookup(comparison[key])
        for i, name in enumerate(names):
            row = lookup.get((name, group))
            if row is None or row[metric] is None:
                continue
            value = row[metric] * 100
            y = i + offset
            ax.scatter(value, y, s=40, color=color, marker=marker, zorder=3)
            text = f"{value:.1f}"
            if show_counts:
                a, b = _counts(row, metric)
                text += f" ({a}/{b})"
            ax.annotate(text, (value, y), xytext=(-7 if value > 90 else 7, 0),
                        textcoords="offset points", ha="right" if value > 90 else "left",
                        va="center", fontsize=8, color=color)
    ax.set_yticks(range(len(names)), [LABELS.get(name, name) for name in names])
    ax.set_ylim(len(names) - 0.5, -0.5)
    ax.set_xlim(-3, 103)
    ax.set_xticks(range(0, 101, 20))
    ax.grid(axis="x", color="#dfe5ea", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)


def _plot_legend(fig, *, anchor=(0.02, 0.95), comparison=None):
    from matplotlib.lines import Line2D

    handles = [Line2D([], [], marker=marker, color=color, linestyle="None", markersize=6, label=_selected_label(comparison) if comparison is not None and key == SELECTED else label)
               for key, label, color, marker, _ in PLOT_POLICIES]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=anchor, ncol=2,
               frameon=False, fontsize=10)


def _group_size(comparison, group):
    counts = {r["total"] for r in comparison[FIXED] if r["group"] == group}
    if len(counts) != 1:
        raise ValueError(f"Expected one shared test case count for {group}.")
    return counts.pop()


def plot_comparison(comparison):
    """Compare precision and recall at two policies, not a threshold-sweep PR curve."""
    import matplotlib.pyplot as plt

    names = _models(comparison)
    metrics = (("accepted_mapping_precision", "Accepted precision (%) →"),
               ("correct_mapping_recall", "Correct mapping recall (%) →"))
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False}):
        fig, axes = plt.subplots(2, 3, figsize=(16, max(8.0, len(names) * 0.9 + 4.4)))
        for row_index, (metric, xlabel) in enumerate(metrics):
            for column_index, group in enumerate(GROUPS):
                ax = axes[row_index, column_index]
                _plot_policy_panel(ax, comparison, group, metric)
                n = _group_size(comparison, group)
                panel = "ABCDEF"[row_index * 3 + column_index]
                ax.set_title(f"{panel}   {group}  (n={n:,})", loc="left", fontsize=11,
                             fontweight="bold", pad=12)
                ax.set_xlabel(xlabel)
        fig.suptitle("Precision and recall on the same test partition", fontsize=16,
                     x=0.025, ha="left", y=0.985)
        _plot_legend(fig, comparison=comparison)
        fig.text(0.025, 0.035,
                 "Top row: accepted precision. Bottom row: correct mapping recall. Higher is better for both metrics.\n"
                 "n = test group size; precision uses accepted cases as its denominator (counts are in the tables).\n"
                 "Development-selected thresholds; retrospective synthetic / ontology-derived data; point estimates without confidence intervals. Missing rates omitted.",
                 fontsize=9, color="#536777", va="bottom")
        fig.subplots_adjust(left=0.145, right=0.98, top=0.83, bottom=0.18,
                            hspace=0.55, wspace=0.68)
    return fig


def plot_rejection(comparison):
    """Plot NO_MATCH false acceptance separately, including raw error counts."""
    import matplotlib.pyplot as plt

    n = _group_size(comparison, "NO_MATCH")
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False}):
        fig, ax = plt.subplots(figsize=(10, max(4.8, len(_models(comparison)) * 0.6 + 2.4)))
        _plot_policy_panel(ax, comparison, "NO_MATCH", "no_match_false_acceptance_rate", show_counts=True)
        ax.set_xlabel("← False acceptance rate (%) — lower is better")
        fig.suptitle(f"NO_MATCH rejection on the same test partition (n={n:,})",
                     fontsize=15, x=0.03, ha="left", y=0.97)
        _plot_legend(fig, anchor=(0.025, 0.92), comparison=comparison)
        fig.text(0.03, 0.035,
                 "Labels: percentage (incorrectly accepted / rejection examples).\n"
                 "Development-selected thresholds; retrospective evaluation; point estimates without confidence intervals. Missing rates omitted.",
                 fontsize=8.5, color="#536777", va="bottom")
        fig.subplots_adjust(left=0.17, right=0.97, top=0.75, bottom=0.24)
    return fig


def plot_aurc(comparison):
    """Plot paired AURCs on a common sample and common horizontal scale."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    names = _models(comparison)
    rows = comparison.get("aurc_test_partition", [])
    lookup = {(r["configuration"], r["group"], r["signal"]): r for r in rows}
    maximum = max((r["aurc"] for r in rows if r["aurc"] is not None), default=0.1)
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False}):
        fig, axes = plt.subplots(2, 2, figsize=(14, max(8, len(names) * .8 + 4)))
        signals = (("similarity", "Top-1 similarity", "#0072B2", "o", -.14),
                   ("mapping_margin", "Top-1 − top-2 margin", "#D55E00", "D", .14))
        for ax, group in zip(axes.flat, (*GROUPS, "ALL_NON_EXACT")):
            counts = {r["eligible_cases"] for r in rows if r["group"] == group}
            total = {r["total_cases"] for r in rows if r["group"] == group}
            for i, name in enumerate(names):
                for signal, _, color, marker, offset in signals:
                    row = lookup.get((name, group, signal))
                    if row is None or row["aurc"] is None:
                        continue
                    value = row["aurc"]
                    ax.scatter(value, i + offset, color=color, marker=marker, s=38)
                    ax.annotate(f"{value:.4f}", (value, i + offset), xytext=(6, 0),
                                textcoords="offset points", va="center", fontsize=8, color=color)
            ax.set_yticks(range(len(names)), [LABELS.get(n, n) for n in names])
            ax.set_ylim(len(names) - .5, -.5)
            ax.set_xlim(0, max(.1, maximum * 1.24))
            ax.set_xlabel("AURC (area) — lower is better")
            ax.set_title(f"{group} · common cases {next(iter(counts), 0)} / {next(iter(total), 0)}", loc="left")
            if not counts or counts == {0}:
                ax.text(.5, .5, "No common paired evidence", ha="center", transform=ax.transAxes)
            ax.grid(axis="x", alpha=.2)
            ax.set_axisbelow(True)
        fig.suptitle("Confidence ordering on common test examples", x=.02, ha="left", fontsize=16)
        fig.legend(handles=[Line2D([], [], marker=m, color=c, linestyle="none", label=l)
                            for _, l, c, m, _ in signals], loc="upper left", bbox_to_anchor=(.02, .95), ncol=2, frameon=False)
        fig.text(.02, .025, "Same cases for every configuration and both signals. Missing evidence is excluded, never scored as zero.\nALL_NON_EXACT includes NO_MATCH and is influenced by group sizes. Descriptive areas; no significance test.", fontsize=9)
        fig.subplots_adjust(left=.14, right=.97, top=.84, bottom=.14, hspace=.42, wspace=.45)
    return fig


def save_comparison(benchmark_dir, comparison, *, figure=None, rejection_figure=None, aurc_figure=None):
    """Save provenance, rates/counts, statuses and optional ranking diagnostics."""
    import matplotlib.pyplot as plt

    markdown_path = bench.save_comparison(benchmark_dir, comparison)
    directory = markdown_path.parent
    html_path = directory / "comparison.html"
    html_path.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>NeSy-X configuration comparison</title></head><body>' + comparison_html(comparison) + '</body></html>', encoding="utf-8")
    records = []
    for key, scope, policy in ((FIXED, "retrospective_test", "fixed"),
                               (SELECTED, "retrospective_test", comparison.get("selected_policy", {}).get("name", "development_selected")),
                               (FULL, "full_exploratory", "fixed")):
        for row in comparison[key]:
            records.append({"evaluation_scope": scope, "threshold_policy": policy, **row})
    for stem, rows in (("comparison-metrics", records), ("comparison-policy-status", comparison.get("configurations", [])),
                       ("comparison-retrieval", comparison.get("retrieval_test_partition", [])),
                       ("comparison-aurc", comparison.get("aurc_test_partition", []))):
        if rows:
            with (directory / f"{stem}.csv").open("w", encoding="utf-8", newline="") as output:
                writer = csv.DictWriter(output, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
    figures = [("test-precision-recall-comparison", figure, plot_comparison),
               ("test-rejection-comparison", rejection_figure, plot_rejection)]
    if comparison.get("aurc_test_partition"):
        figures.append(("test-aurc-comparison", aurc_figure, plot_aurc))
    for stem, supplied, factory in figures:
        own_figure = supplied is None
        current = factory(comparison) if own_figure else supplied
        try:
            current.savefig(directory / f"{stem}.png", dpi=300, facecolor="white")
            with plt.rc_context({"svg.fonttype": "none"}):
                current.savefig(directory / f"{stem}.svg", facecolor="white")
        finally:
            if own_figure:
                plt.close(current)
    return html_path
