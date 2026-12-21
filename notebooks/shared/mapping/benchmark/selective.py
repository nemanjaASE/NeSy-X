"""Exploratory selective mapping: development-only cost-sensitive threshold selection and empirical constraints.

Reference-based utilities are not clinical costs, posterior probabilities, or
statistical guarantees. EXACT/pending controls never enter policy selection.
The legacy threshold family and tie rules are retained for a direct c=0 check.
"""

from __future__ import annotations

import math
from numbers import Real
from pathlib import Path

import numpy as np

from .candidates import validate_prediction
from ...files import json_hash, sha256_bytes, write_json
from .protocol import GROUPS, SCORED
from .thresholds import validate_split

MAPPING_GROUPS = GROUPS[1:-1]
SELECTION_GROUPS = GROUPS[1:]
CRITERION_ID = "macro-cost-sensitive-mapping-utility-v1"
CONSTRAINT_ID = "max-coverage-per-group-empirical-precision-v1"


def _number(value, name: str, *, lower=0.0, upper=None) -> float:
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number.")
    if value < lower or (upper is not None and value > upper):
        raise ValueError(f"{name} is outside the supported range.")
    return float(value)


def _validated_pairs(cases: list[dict], predictions: list[dict]) -> list[tuple[dict, dict]]:
    if len(cases) != len(predictions):
        raise ValueError("Cases and predictions must be aligned.")
    seen = set()
    for case, prediction in zip(cases, predictions, strict=True):
        if case["id"] in seen or case["input_text"] != prediction["input_symptom"]:
            raise ValueError("Case identifiers or prediction order disagree.")
        seen.add(case["id"])
        validate_prediction(prediction)
        if case["annotation_status"] in SCORED and case["group"] in SELECTION_GROUPS:
            expected = "reject" if case["group"] == "NO_MATCH" else "map"
            if case["expected_action"] != expected:
                raise ValueError("Threshold-policy analysis requires mapping references in mapping groups and rejection references in NO_MATCH.")
    return [(c, p) for c, p in zip(cases, predictions, strict=True)
            if c["annotation_status"] in SCORED and c["group"] in SELECTION_GROUPS]


def _outcomes(n: int, accepted: int, ca: int, top1: int, *, rejection: bool) -> dict:
    wa, ab = accepted - ca, n - accepted
    return {
        "cases": n, "accepted": accepted, "CA": ca, "WA": wa, "AB": ab,
        "correct_rejections": ab if rejection else 0,
        "correct_top1": top1,
        "coverage": accepted / n if n else None,
        "precision": ca / accepted if accepted else None,
        "risk": wa / accepted if accepted else None,
        "top1_accuracy": top1 / n if n and not rejection else None,
        "correct_mapping_recall": ca / n if n and not rejection else None,
        "no_match_false_acceptance_rate": accepted / n if n and rejection else None,
    }


def _summaries(pairs, thresholds: list[float]) -> list[dict]:
    """Compute grouped outcomes for a threshold grid with sorted prefix counts."""
    prepared = {}
    for group in SELECTION_GROUPS:
        rows = [(c, p) for c, p in pairs if c["group"] == group]
        scores = np.asarray([p["similarity"] for _, p in rows], dtype=float)
        correct = np.asarray([c["expected_action"] == "map" and p["mapped_uri"] == c["expected_uri"]
                              for c, p in rows], dtype=int)
        order = np.argsort(scores, kind="stable")
        cumulative = np.concatenate(([0], np.cumsum(correct[order])))
        prepared[group] = (scores[order], cumulative)
    outputs = []
    for threshold in thresholds:
        groups = {}
        for group, (scores, cumulative) in prepared.items():
            cut = int(np.searchsorted(scores, threshold, side="left"))
            n, top1 = len(scores), int(cumulative[-1])
            groups[group] = _outcomes(n, n - cut, top1 - int(cumulative[cut]), top1,
                                       rejection=group == "NO_MATCH")
        pooled = _outcomes(sum(g["cases"] for g in groups.values()),
                           sum(g["accepted"] for g in groups.values()),
                           sum(g["CA"] for g in groups.values()),
                           sum(g["correct_top1"] for g in groups.values()), rejection=False)
        pooled["correct_rejections"] = groups["NO_MATCH"]["correct_rejections"]
        # A pooled all-expression denominator is not a mapping-only recall.
        pooled["top1_accuracy"] = pooled["correct_mapping_recall"] = None
        outputs.append({"threshold": threshold, "groups": groups, "pooled": pooled})
    return outputs


def _development_grid(pairs) -> list[dict]:
    if set(c["group"] for c, _ in pairs) != set(SELECTION_GROUPS):
        raise ValueError("Development data must contain all four non-EXACT scored groups.")
    # Same candidate family as the existing selector: >=, bounded to [-1, 1].
    thresholds = sorted({-1.0, 1.0, *(float(np.nextafter(p["similarity"], np.inf))
                         for _, p in pairs if -1 <= np.nextafter(p["similarity"], np.inf) <= 1)})
    return _summaries(pairs, thresholds)


def _utility(row: dict, cost: float) -> float:
    return float(np.mean([
        ((g["correct_rejections"] if name == "NO_MATCH" else g["CA"]) - cost * g["WA"]) / g["cases"]
        for name, g in row["groups"].items()
    ]))


def _select_cost(curve: list[dict], cost: float) -> dict:
    best = max(curve, key=lambda r: (
        _utility(r, cost), r["pooled"]["precision"] if r["pooled"]["precision"] is not None else -1,
        r["threshold"],
    ))
    return {"status": "selected", "criterion_id": CRITERION_ID, "cost": cost,
            "threshold": best["threshold"], "development_macro_utility": _utility(best, cost)}


def select_cost_sensitive_threshold(development_cases: list[dict], predictions: list[dict], *, cost: float = 2.0) -> dict:
    """Maximize macro utility using only supplied development examples.

    Mapping CA=+1, WA=-cost, AB=0; NO_MATCH AB=+1, WA=-cost.
    Equal group weights; ties use pooled precision then a higher threshold.
    c=0 equals the legacy objective with this same finite candidate family.
    """
    cost = _number(cost, "cost")
    return _select_cost(_development_grid(_validated_pairs(development_cases, predictions)), cost)


def _select_constrained(curve, *, precision_target, max_false_acceptance, min_accepted):
    eligible = [row for row in curve if all(
        row["groups"][group]["accepted"] >= min_accepted
        and row["groups"][group]["precision"] is not None
        and row["groups"][group]["precision"] >= precision_target for group in MAPPING_GROUPS
    ) and row["groups"]["NO_MATCH"]["no_match_false_acceptance_rate"] <= max_false_acceptance]
    policy = {
        "criterion_id": CONSTRAINT_ID, "precision_target": precision_target,
        "max_no_match_false_acceptance": max_false_acceptance,
        "min_accepted_per_mapping_group": min_accepted,
        "coverage_objective": "pooled_non_exact_development",
    }
    if not eligible:
        return {**policy, "status": "infeasible", "threshold": None,
                "reason": "No candidate threshold satisfies every development constraint and minimum support."}
    best = max(eligible, key=lambda row: (row["pooled"]["coverage"], row["pooled"]["precision"], row["threshold"]))
    return {**policy, "status": "selected", "threshold": best["threshold"]}


def risk_coverage(cases: list[dict], predictions: list[dict], *, signal: str = "similarity") -> list[dict]:
    """Return empirical curves and right-endpoint step AURC with whole ties.

    Higher scores are ranked first. All equal confidence scores enter together;
    AURC=sum((coverage_i-coverage_previous)*risk_i). Risk at zero acceptance is
    undefined, not zero. NO_MATCH has no separate AURC; its false acceptances
    count as errors in the explicitly pooled non-EXACT curve. Missing margins
    are excluded with visible denominators; no confidence calibration is implied.
    """
    if signal not in {"similarity", "mapping_margin"}:
        raise ValueError("Unsupported confidence signal.")
    pairs = _validated_pairs(cases, predictions)
    reports = []
    for group in (*MAPPING_GROUPS, "ALL_NON_EXACT"):
        selected = [(c, p) for c, p in pairs if group == "ALL_NON_EXACT" or c["group"] == group]
        available = [(c, p) for c, p in selected if p.get(signal) is not None]
        blocks = {}
        for case, prediction in available:
            confidence = _number(prediction[signal], signal, lower=-1 - 1e-12 if signal == "similarity" else 0)
            correct = case["expected_action"] == "map" and case["expected_uri"] == prediction["mapped_uri"]
            block = blocks.setdefault(confidence, [0, 0])
            block[0] += 1
            block[1] += int(not correct)
        accepted = wrong = 0
        area = 0.0
        curve = [{"confidence": None, "accepted": 0, "wrong_accepted": 0, "coverage": 0.0, "risk": None}]
        for confidence in sorted(blocks, reverse=True):
            count, errors = blocks[confidence]
            accepted += count
            wrong += errors
            risk = wrong / accepted
            area += count / len(available) * risk
            curve.append({"confidence": confidence, "accepted": accepted, "wrong_accepted": wrong,
                          "coverage": accepted / len(available), "risk": risk})
        reports.append({"group": group, "signal": signal, "cases": len(selected),
                        "eligible_cases": len(available), "missing_signal_cases": len(selected) - len(available),
                        "aurc": area if available else None, "curve": curve})
    return reports


def analyze_threshold_policies(result: dict, cases: list[dict], predictions: list[dict], split: dict, *,
               primary_cost: float = 2.0, costs=(0, 1, 2, 4, 9), precision_target=0.95,
               max_false_acceptance=0.05, min_accepted=20) -> dict:
    """Select all policies on development and apply them unchanged to test.

    Return fixed, legacy, primary cost-sensitive threshold selection, cost sensitivity and empirical-constraint
    policies, CA/WA/AB outcomes, development curves and descriptive AURCs.
    This is retrospective exploratory analysis. No pipeline policy is updated.
    """
    primary_cost = _number(primary_cost, "primary_cost")
    costs = sorted({_number(c, "cost") for c in costs} | {0.0, primary_cost})
    precision_target = _number(precision_target, "precision_target", upper=1)
    max_false_acceptance = _number(max_false_acceptance, "max_false_acceptance", upper=1)
    if type(min_accepted) is not int or min_accepted < 1:
        raise ValueError("min_accepted must be a positive integer.")
    validate_split(split, cases, result["test_file_sha256"])
    pairs = _validated_pairs(cases, predictions)
    parts = {name: [(c, p) for c, p in pairs if split["assignments"][c["id"]] == name]
             for name in ("development", "test")}
    if not parts["test"]:
        raise ValueError("Retrospective test partition is empty.")
    curve = _development_grid(parts["development"])
    policies = [{"name": "fixed", "status": "selected", "criterion_id": "fixed-config-threshold-v1",
                 "cost": None, "threshold": result["threshold"]}]
    for cost in costs:
        selected = _select_cost(curve, cost)
        name = "legacy" if cost == 0 else "cost_sensitive_primary" if cost == primary_cost else f"cost_sensitive_c_{cost:g}"
        policies.append({"name": name, **selected})
    constrained = _select_constrained(curve, precision_target=precision_target,
                                      max_false_acceptance=max_false_acceptance, min_accepted=min_accepted)
    policies.append({"name": "empirical_constraints", **constrained})
    for policy in policies:
        policy["evaluation"] = ({part: _summaries(values, [policy["threshold"]])[0]
                                 for part, values in parts.items()} if policy["status"] == "selected" else None)
    curves = []
    for part, values in parts.items():
        part_cases, part_predictions = [v[0] for v in values], [v[1] for v in values]
        for signal in ("similarity", "mapping_margin"):
            curves.extend(dict(row, partition=part) for row in risk_coverage(part_cases, part_predictions, signal=signal))
    return {
        "schema_version": "1.0", "analysis_id": "semantic-mapping-threshold-policies-v1",
        "source_run_id": result["run_id"], "config_name": result["config_name"],
        "test_file_sha256": result["test_file_sha256"], "ontology_file_sha256": result["ontology_file_sha256"],
        "split_sha256": json_hash(split), "evaluation_status": "retrospective_exploratory",
        "parameters": {"primary_cost": primary_cost, "costs": costs, "precision_target": precision_target,
                       "max_no_match_false_acceptance": max_false_acceptance, "min_accepted_per_mapping_group": min_accepted},
        "selection": {"partition": "development", "groups": list(SELECTION_GROUPS),
                      "group_weight": 0.25, "criterion_id": CRITERION_ID,
                      "candidate_rule": "-1, 1, and nextafter(score, +inf) when inside [-1, 1]; same family as legacy",
                      "tie_break": ["higher pooled accepted precision", "higher threshold"],
                      "utility": {"mapping": {"CA": 1, "WA": "-c", "AB": 0}, "NO_MATCH": {"WA": "-c", "AB": 1}},
                      "development_case_ids_sha256": json_hash([c["id"] for c, _ in parts["development"]])},
        "policies": policies, "development_curve": [dict(row, macro_utility_by_cost={str(c): _utility(row, c) for c in costs}) for row in curve],
        "risk_coverage": curves,
        "aurc_definition": "right-endpoint step sum over complete equal-score blocks; zero-coverage risk undefined",
        "notes": [
            "c=2 is an assumed experimental cost, not a clinically validated cost. c=9 does not guarantee 90% precision.",
            "Precision constraints are empirical development constraints, not probabilities or statistical safety guarantees.",
            "Costs and test outcomes have already been inspected; comparisons are retrospective and exploratory.",
            "Top-k and margin do not change the top-1 threshold rule. Cost-sensitive selection can run on legacy top-1-only predictions.",
            "Margin and cosine AURCs should be compared on the same eligible cases; inspect missing-signal counts.",
            "Pooled metrics depend on group sizes. NO_MATCH has false acceptance rate, not a useful separate AURC.",
        ],
    }


def plot_aurc_comparison(analysis: dict, *, partition="test"):
    """Plot paired horizontal bars for stored cosine and margin AURCs.

    Use the same zero-based horizontal scale across development and test.
    No metric is recalculated. Missing scores are labelled unavailable, rather
    than drawn as zeros; different sample counts are displayed explicitly.
    Return an open Matplotlib figure for the caller to display, save and close.
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    from matplotlib.ticker import MaxNLocator, FormatStrFormatter

    if partition not in {"development", "test"}:
        raise ValueError("Partition must be development or test.")
    groups = (*MAPPING_GROUPS, "ALL_NON_EXACT")
    records = {(r["group"], r["signal"]): r for r in analysis["risk_coverage"]
               if r["partition"] == partition}
    signals = (("similarity", -.18, "#2563eb", "Order by top-1 similarity"),
               ("mapping_margin", .18, "#d97706", "Order by top-1 minus top-2 margin"))
    available = [r["aurc"] for r in analysis["risk_coverage"] if r["aurc"] is not None]
    if any(not math.isfinite(v) or not 0 <= v <= 1 + 1e-12 for v in available):
        raise ValueError("AURC values must be finite and between zero and one.")
    xmax = max(.10, max(available, default=0) * 1.20)
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 11,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.spines.left": False, "axes.edgecolor": "#cbd5e1",
                         "figure.facecolor": "white", "axes.facecolor": "white",
                         "text.color": "#17324d", "axes.labelcolor": "#17324d",
                         "xtick.color": "#475569", "ytick.color": "#17324d"}):
        fig, ax = plt.subplots(figsize=(10.8, 6.3))
        fig.subplots_adjust(left=.23, right=.97, top=.72, bottom=.18)
        fig.text(.06, .935, "Which ordering produces lower accumulated risk?",
                 fontsize=18, weight="bold", color="#17324d")
        fig.text(.06, .883,
                 f"{analysis['config_name']}  ·  {partition.title()} partition  ·  Lower AURC is better",
                 fontsize=11, color="#64748b")
        labels, partial = [], []
        for i, group in enumerate(groups):
            rows = [records.get((group, signal), {}) for signal, *_ in signals]
            counts = [row.get("eligible_cases", 0) for row in rows]
            equal_complete = (counts[0] == counts[1] == rows[0].get("cases") == rows[1].get("cases")
                              and all(row.get("missing_signal_cases", 0) == 0 for row in rows))
            n = f"n={counts[0]:,}" if equal_complete else f"n(A/B)={counts[0]:,}/{counts[1]:,}"
            labels.append(("All non-EXACT\ncombined" if group == "ALL_NON_EXACT" else group) + f"  ({n})")
            if not equal_complete:
                partial.append(group)
            for signal, offset, colour, _ in signals:
                value = records.get((group, signal), {}).get("aurc")
                position = i + offset
                if value is None:
                    ax.text(xmax * .015, position, "Unavailable", va="center", fontsize=10, color=colour)
                else:
                    ax.barh(position, value, height=.29, color=colour, zorder=3)
                    ax.text(value + xmax * .013, position, f"{value:.4f}", va="center", fontsize=10, color=colour)
        ax.set_yticks(range(len(groups)), labels)
        ax.set_ylim(len(groups) - .5, -.5)
        ax.set_xlim(0, xmax)
        ax.set_xlabel("AURC · area under the risk–coverage curve", labelpad=12)
        ax.tick_params(axis="y", length=0, pad=12)
        ax.xaxis.set_major_locator(MaxNLocator(6))
        ax.xaxis.set_major_formatter(FormatStrFormatter("%.2f" if xmax < .2 else "%.1f"))
        ax.grid(axis="x", color="#e2e8f0", zorder=0)
        ax.axhline(2.5, color="#cbd5e1", linewidth=.8, linestyle="--")
        fig.legend(handles=[Patch(color=colour, label=label) for _, _, colour, label in signals],
                   loc="upper left", bbox_to_anchor=(.052, .838), ncol=2, frameon=False, fontsize=10.5)
        caption = ("Available samples differ or are incomplete; A/B counts refer to similarity/margin."
                   if partial else "Compare the two bars within each group. The combined row includes unequal group sizes.")
        fig.text(.06, .055, caption, fontsize=10, color="#64748b")
    return fig


def plot_risk_coverage(analysis: dict, *, partition="test"):
    """Plot cosine/margin curves and fixed, legacy and primary operating points."""
    import matplotlib.pyplot as plt

    if partition not in {"development", "test"}:
        raise ValueError("Partition must be development or test.")
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)
    colours = {"similarity": "#2563eb", "mapping_margin": "#d97706"}
    names = {"similarity": "Top-1 similarity", "mapping_margin": "Top-1 minus top-2 margin"}
    for ax, group in zip(axes.flat, (*MAPPING_GROUPS, "ALL_NON_EXACT"), strict=True):
        for signal in colours:
            record = next(r for r in analysis["risk_coverage"] if r["partition"] == partition and r["group"] == group and r["signal"] == signal)
            points = record["curve"][1:]
            if points:
                ax.step([r["coverage"] for r in points], [r["risk"] for r in points], where="pre",
                        color=colours[signal], label=f"{names[signal]} (AURC={record['aurc']:.3f}, n={record['eligible_cases']})")
        for name, marker in (("fixed", "o"), ("legacy", "x"), ("cost_sensitive_primary", "*")):
            policy = next((p for p in analysis["policies"] if p["name"] == name and p["status"] == "selected"), None)
            if policy:
                outcome = policy["evaluation"][partition]
                row = outcome["pooled"] if group == "ALL_NON_EXACT" else outcome["groups"][group]
                if row["risk"] is not None:
                    ax.scatter(row["coverage"], row["risk"], marker=marker, s=70, color="#172b4d", label=name, zorder=4)
        ax.set(title=group, xlabel="Coverage (accepted / eligible)", ylabel="Risk (wrong / accepted)", xlim=(0, 1.02), ylim=(-0.02, 1.02))
        ax.grid(alpha=0.2)
        ax.legend(fontsize=7, loc="best")
    fig.suptitle(f"{analysis['config_name']} · {partition} · retrospective exploratory analysis", fontsize=12)
    return fig


def save_threshold_policies(source_path: str | Path, analysis: dict, *, figure=None) -> Path:
    """Save a linked analysis with AURC figures and optional risk–coverage figure.

    The HTML includes its own embedded AURC images. PNG/SVG summaries for both
    partitions are exported for reuse; JSON metric values remain unchanged.
    """
    from ...files import export_id
    from .report import threshold_policies_html, threshold_policies_markdown

    source_path = Path(source_path)
    import json
    source_bytes = source_path.read_bytes()
    source = json.loads(source_bytes)
    for key in ("run_id", "test_file_sha256", "ontology_file_sha256"):
        analysis_key = "source_run_id" if key == "run_id" else key
        if source[key] != analysis[analysis_key]:
            raise ValueError("threshold policy analysis does not belong to this source result.")
    exported = {**analysis, "source_run_path": str(source_path.resolve()),
                "source_run_sha256": sha256_bytes(source_bytes)}
    directory = source_path.parent / "threshold-policies" / export_id()
    directory.mkdir(parents=True, exist_ok=False)
    output = directory / "threshold-policies.json"
    write_json(output, exported)
    (directory / "results.md").write_text(threshold_policies_markdown(exported), encoding="utf-8")
    (directory / "results.html").write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Threshold policy analysis</title><body>' + threshold_policies_html(exported) + '</body></html>', encoding="utf-8")
    import matplotlib.pyplot as plt
    for partition in ("test", "development"):
        aurc_figure = plot_aurc_comparison(exported, partition=partition)
        try:
            aurc_figure.savefig(directory / f"aurc-comparison-{partition}.png", dpi=180, bbox_inches="tight")
            aurc_figure.savefig(directory / f"aurc-comparison-{partition}.svg", bbox_inches="tight")
        finally:
            plt.close(aurc_figure)
    if figure is not None:
        figure.savefig(directory / "risk-coverage.svg", bbox_inches="tight")
        figure.savefig(directory / "risk-coverage.png", dpi=180, bbox_inches="tight")
    return output
