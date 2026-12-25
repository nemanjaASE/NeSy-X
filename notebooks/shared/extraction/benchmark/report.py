"""Reports for the symptom extraction benchmark notebooks, in the shared notebook report style."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from ...paths import relative_to_notebooks
from ...presentation import render_report
from .cases import PARTS

RUN_EYEBROW = "NeSy-X · Symptom extraction benchmark 01"
COMPARE_EYEBROW = "NeSy-X · Symptom extraction benchmark 03"
PROMPTS_EYEBROW = "NeSy-X · Symptom extraction benchmark 02"
GROUP_TEXT = {
    "simple": "Simple complaints", "denied": "With denied symptoms", "everyday": "Everyday wording",
    "context": "Symptoms of others or from the past", "long": "Longer accounts", "informal": "Informal, with typing errors",
}


def _column(key: str, label: str, fmt: str = "text", **extra) -> dict:
    return {"key": key, "label": label, "format": fmt, **extra}


def cases_html(cases: list[dict], part: str) -> str:
    """How many cases are used and what they contain, with one example per group."""
    counts = Counter(case["group"] for case in cases)
    rows = []
    for group, count in counts.items():
        example = next(case for case in cases if case["group"] == group)
        rows.append({"group": GROUP_TEXT[group], "cases": count, "example": example["text"],
                     "present": ", ".join(example["present"]) or "—", "absent": ", ".join(example["absent"]) or "—"})
    return render_report(eyebrow=RUN_EYEBROW, title="Which cases are used?", cards=[
        {"label": "Cases from", "value": PARTS[part], "tone": "selected"},
        {"label": "Cases", "value": len(cases), "format": "integer"},
        {"label": "Present symptoms", "value": sum(len(c["present"]) for c in cases), "format": "integer"},
        {"label": "Denied symptoms", "value": sum(len(c["absent"]) for c in cases), "format": "integer"},
    ], tables=[{"title": "Groups of cases", "rows": rows, "columns": [
        _column("group", "Group"), _column("cases", "Cases", "integer"), _column("example", "Example"),
        _column("present", "Expected present"), _column("absent", "Expected absent")]}], notes=[])


def readiness_html(models: list[str], installed: list[str]) -> str:
    """Which of the configured models are downloaded."""
    available = {name.lower() for name in installed}
    rows = [{"model": m, "status": "Downloaded" if m.lower() in available else "Missing",
             "command": "—" if m.lower() in available else f"ollama pull {m}"} for m in models]
    return render_report(eyebrow=RUN_EYEBROW, title="Are the models ready?", cards=[], tables=[
        {"title": "Models", "rows": rows, "columns": [
            _column("model", "Model"), _column("status", "Status"), _column("command", "Command to download it")]}],
        notes=["Missing models are skipped; they can be run later."])


def runs_html(saved: list[tuple[dict, Path]]) -> str:
    """Speed, memory and usable answers of the runs that were just saved."""
    rows = [{"model": run["model"]["name"], "prompt": run["prompt"], "gpu": run["gpu_share"],
             "seconds": sum(a["seconds"] for a in run["answers"]) / len(run["answers"]),
             "usable": sum(a["usable"] for a in run["answers"]), "cases": len(run["answers"]),
             "share": sum(a["usable"] for a in run["answers"]) / len(run["answers"]),
             "path": relative_to_notebooks(path)} for run, path in saved]
    slow = [row["model"] for row in rows if row["gpu"] is not None and row["gpu"] < 0.999]
    return render_report(eyebrow=RUN_EYEBROW, title="Did the runs succeed?", cards=[], tables=[
        {"title": "Saved runs", "rows": rows, "columns": [
            _column("model", "Model"), _column("prompt", "Prompt"),
            _column("gpu", "In GPU memory", "percent"),
            _column("seconds", "Seconds per case", "decimal", precision=2),
            _column("share", "Usable answers", "percent", numerator_key="usable", denominator_key="cases"),
            _column("path", "Saved to")]}],
        notes=[f"Not entirely in GPU memory: {', '.join(slow)}. The answers are valid, but the time per case is not "
               "comparable. Close other programs and run the model again to measure its speed."] if slow else [])


def _rows(comparison: dict) -> list[dict]:
    rows = []
    for m in comparison["models"]:
        low, high = m["f1_interval"]
        behind = m["behind_first"]
        rows.append({
            **{k: m[k] for k in ("model", "f1", "reversed", "unusable", "seconds_per_case")},
            "interval": f"{low:.3f} to {high:.3f}",
            "behind": "—" if m is comparison["models"][0] else
            f"{behind['mean']:.3f} ({behind['interval'][0]:.3f} to {behind['interval'][1]:.3f})",
            "verdict": "Highest F1" if m is comparison["models"][0] else
            "Lower" if m["clearly_behind"] else "Not clearly different",
            "present_found": m["present"]["found"], "present_correct": m["present"]["correct"],
            "present_expected": m["present"]["expected"], "extra": m["present"]["extra"] + m["absent"]["extra"],
            "absent_found": m["absent"]["found"], "absent_correct": m["absent"]["correct"],
            "absent_expected": m["absent"]["expected"], "groups": m["groups"],
            "first": m is comparison["models"][0],
        })
    return rows


def ranking_html(comparison: dict) -> str:
    """Models by mean F1, with intervals and the paired difference from the first model."""
    rows = _rows(comparison)
    return render_report(eyebrow=COMPARE_EYEBROW, title="Which model extracts symptoms best?", cards=[
        {"label": "Cases from", "value": PARTS[comparison["part"]]},
        {"label": "Cases", "value": comparison["models"][0]["cases"], "format": "integer"},
        {"label": "Highest F1", "value": rows[0]["model"], "tone": "selected"},
    ], tables=[{"title": "Models by F1", "rows": rows, "highlight_key": "first", "columns": [
        _column("model", "Model"), _column("f1", "F1", "decimal", precision=3), _column("interval", "95% interval"),
        _column("behind", "Behind the first (95% interval)"), _column("verdict", "Compared with the first")]}], notes=[])


def errors_html(comparison: dict) -> str:
    """What kinds of errors each model makes."""
    return render_report(eyebrow=COMPARE_EYEBROW, title="What errors do the models make?", cards=[], tables=[
        {"title": "Findings", "rows": _rows(comparison), "highlight_key": "first", "columns": [
            _column("model", "Model"),
            _column("present_found", "Present symptoms found", "percent", numerator_key="present_correct",
                    denominator_key="present_expected"),
            _column("absent_found", "Denied symptoms found", "percent", numerator_key="absent_correct",
                    denominator_key="absent_expected"),
            _column("reversed", "Present and denied confused", "integer"), _column("extra", "Not in the text", "integer"),
            _column("unusable", "Unusable answers", "integer"),
            _column("seconds_per_case", "Seconds per case", "decimal", precision=2)]}], notes=[])


def groups_html(comparison: dict) -> str:
    """Mean F1 per group of cases."""
    groups = list(comparison["models"][0]["groups"])
    rows = [{"model": r["model"], "first": r["first"], **r["groups"]} for r in _rows(comparison)]
    return render_report(eyebrow=COMPARE_EYEBROW, title="Which cases are difficult?", cards=[], tables=[
        {"title": "F1 per group of cases", "rows": rows, "highlight_key": "first", "columns": [
            _column("model", "Model"), *(_column(g, GROUP_TEXT[g], "decimal", precision=3) for g in groups)]}], notes=[])


def examples_html(comparison: dict, cases: list[dict], model: str, *, maximum: int = 15) -> str:
    """The cases in which one model did worst, with what it missed and added."""
    text = {case["id"]: case["text"] for case in cases}
    scores = next(m for m in comparison["models"] if m["model"] == model)["scores"]
    worst = sorted((s for s in scores if s["f1"] < 1), key=lambda s: (s["f1"], s["id"]))
    join = lambda s, kind: "; ".join([*s[f"present_{kind}"], *(f"no {t}" for t in s[f"absent_{kind}"])]) or "—"
    rows = [{"id": s["id"], "text": text[s["id"]], "f1": s["f1"], "missed": join(s, "missed"),
             "extra": join(s, "extra")} for s in worst[:maximum]]
    return render_report(eyebrow=COMPARE_EYEBROW, title=f"Where does {model} fail?", cards=[
        {"label": "Cases without an error", "value": len(scores) - len(worst), "format": "integer"},
        {"label": "Cases with an error", "value": len(worst), "format": "integer"},
    ], tables=[{"title": f"Lowest F1 (at most {maximum} cases)", "rows": rows, "columns": [
        _column("id", "Case"), _column("text", "Text"), _column("f1", "F1", "decimal", precision=2),
        _column("missed", "Missed"), _column("extra", "Extracted but not expected")]}], notes=[])


def unmatched_html(wordings: list[dict]) -> str:
    """Extracted wordings that were not expected, without model names."""
    rows = [{**w, "expected": ", ".join(w["expected"]) or "—", "wordings": ", ".join(w["wordings"]),
             "polarity": "Present" if w["polarity"] == "present" else "Absent"} for w in wordings]
    return render_report(eyebrow=COMPARE_EYEBROW, title="Is a correct wording being counted as an error?", cards=[
        {"label": "Entries to read", "value": len(rows), "format": "integer"},
    ], tables=[{"title": "Extracted but not expected, all models together", "rows": rows, "collapsed": True, "columns": [
        _column("id", "Case"), _column("text", "Text"), _column("polarity", "Polarity"),
        _column("expected", "Expected"), _column("wordings", "Extracted wordings")]}], notes=[])


def saved_html(folder: Path, *, eyebrow: str = COMPARE_EYEBROW) -> str:
    """Where the comparison was saved."""
    rows = [{"file": path.name, "path": relative_to_notebooks(path)} for path in sorted(folder.iterdir())]
    return render_report(eyebrow=eyebrow, title="What is saved?", cards=[], tables=[
        {"title": "Files", "rows": rows, "columns": [_column("file", "File"), _column("path", "Path")]}], notes=[])


def _change(row: dict) -> dict:
    """Texts for F1, its interval and the difference from the first prompt."""
    change = row["change"]
    low, high = change["interval"] if change else (0, 0)
    return {
        "interval": "{:.3f} to {:.3f}".format(*row["f1_interval"]),
        "change": f"{change['mean']:+.3f} ({low:+.3f} to {high:+.3f})" if change else "—",
        "verdict": "Reference" if not change else "Better" if low > 0 else "Worse" if high < 0 else "Not clearly different",
    }


def _prompt_tables(comparison: dict) -> tuple[list[dict], list[dict]]:
    tables = []
    for source in (comparison["prompts"], comparison["rows"]):
        best = max(source, key=lambda row: row["f1"])
        tables.append([{**row, **_change(row), "best": row is best} for row in source])
    return tables[0], tables[1]


def _effect_rows(comparison: dict) -> list[dict]:
    """What the revised rules and the examples add, each measured with everything else equal."""
    return [{"added": e["added"], "compared": f"{e['to']} with {e['from']}",
             "change": f"{e['mean']:+.3f} ({e['interval'][0]:+.3f} to {e['interval'][1]:+.3f})",
             "verdict": "Better" if e["interval"][0] > 0 else "Worse" if e["interval"][1] < 0 else "Not clearly different"}
            for e in comparison["effects"]]


def prompts_html(comparison: dict) -> str:
    """F1 of every prompt on average, per group of cases and per model, and the effect of rules and examples."""
    prompts, rows = _prompt_tables(comparison)
    groups = list(prompts[0]["groups"])
    best, first = next(row for row in rows if row["best"]), prompts[0]["prompt"]
    figures = [_column("f1", "F1", "decimal", precision=3), _column("interval", "95% interval"),
               _column("change", f"Change from {first} (95% interval)"), _column("verdict", f"Compared with {first}")]
    return render_report(eyebrow=PROMPTS_EYEBROW, title="Which prompt works best?", cards=[
        {"label": "Cases from", "value": PARTS[comparison["part"]]},
        {"label": "Cases", "value": rows[0]["cases"], "format": "integer"},
        {"label": "Models", "value": prompts[0]["models"], "format": "integer"},
        {"label": "Highest F1", "value": f"{best['model']}, {best['prompt']}", "tone": "selected"},
    ], tables=[
        {"title": "Average over the models", "rows": prompts, "highlight_key": "best",
         "columns": [_column("prompt", "Prompt"), *figures]},
        {"title": "What do the rules and the examples add?", "rows": _effect_rows(comparison), "columns": [
            _column("added", "Added"), _column("compared", "Compared prompts"),
            _column("change", "Change in F1 (95% interval)"), _column("verdict", "Result")]},
        {"title": "Average F1 per group of cases", "highlight_key": "best",
         "rows": [{**row, **row["groups"]} for row in prompts],
         "columns": [_column("prompt", "Prompt"),
                     *(_column(group, GROUP_TEXT[group], "decimal", precision=3) for group in groups)]},
        {"title": "Every model", "rows": rows, "highlight_key": "best", "columns": [
            _column("model", "Model"), _column("prompt", "Prompt"), *figures,
            _column("reversed", "Present and denied confused", "integer"),
            _column("unusable", "Unusable answers", "integer"),
            _column("seconds_per_case", "Seconds per case", "decimal", precision=2)]},
    ], notes=[])


def prompts_markdown(comparison: dict) -> str:
    """The comparison of prompts as a Markdown document."""
    prompts, rows = _prompt_tables(comparison)
    first, groups = prompts[0]["prompt"], list(prompts[0]["groups"])
    return "\n".join([
        "# Symptom extraction: comparison of prompts", "",
        f"Run `{comparison['run_id']}` · {PARTS[comparison['part']]} · {rows[0]['cases']} cases · "
        f"cases fingerprint `{comparison['cases_sha256'][:12]}`", "",
        f"## Average over {prompts[0]['models']} models", "",
        f"| Prompt | F1 | 95% interval | Change from {first} | Compared with {first} |", "|---|---:|---|---|---|",
        *(f"| {r['prompt']} | {r['f1']:.3f} | {r['interval']} | {r['change']} | {r['verdict']} |" for r in prompts), "",
        "## Effect of the rules and the examples", "",
        "| Added | Compared prompts | Change in F1 (95% interval) | Result |", "|---|---|---|---|",
        *(f"| {r['added']} | {r['compared']} | {r['change']} | {r['verdict']} |" for r in _effect_rows(comparison)), "",
        "## Average F1 per group of cases", "",
        "| Prompt | " + " | ".join(GROUP_TEXT[g] for g in groups) + " |", "|---|" + "---:|" * len(groups),
        *(f"| {r['prompt']} | " + " | ".join(f"{r['groups'][g]:.3f}" for g in groups) + " |" for r in prompts), "",
        "## Every model", "",
        f"| Model | Prompt | F1 | 95% interval | Change from {first} | Compared with {first} | "
        "Present and denied confused | Unusable answers | Seconds per case |",
        "|---|---|---:|---|---|---|---:|---:|---:|",
        *(f"| {r['model']} | {r['prompt']} | {r['f1']:.3f} | {r['interval']} | {r['change']} | {r['verdict']} | "
          f"{r['reversed']} | {r['unusable']} | {r['seconds_per_case']:.2f} |" for r in rows), ""])


def comparison_markdown(comparison: dict) -> str:
    """The comparison as a Markdown document."""
    percent = lambda value: "—" if value is None else f"{value:.1%}"
    rows, groups = _rows(comparison), list(comparison["models"][0]["groups"])
    lines = [
        "# Symptom extraction: comparison of models", "",
        f"Run `{comparison['run_id']}` · {PARTS[comparison['part']]} · {comparison['models'][0]['cases']} cases · "
        f"cases fingerprint `{comparison['cases_sha256'][:12]}`", "",
        "| Model | F1 | 95% interval | Behind the first | Compared with the first |",
        "|---|---:|---|---|---|",
        *(f"| {r['model']} | {r['f1']:.3f} | {r['interval']} | {r['behind']} | {r['verdict']} |"
          for r in rows), "", "## Errors", "",
        "| Model | Present symptoms found | Denied symptoms found | Present and denied confused | Not in the text | "
        "Unusable answers | Seconds per case |", "|---|---:|---:|---:|---:|---:|---:|",
        *(f"| {r['model']} | {percent(r['present_found'])} | {percent(r['absent_found'])} | {r['reversed']} | "
          f"{r['extra']} | {r['unusable']} | {r['seconds_per_case']:.2f} |" for r in rows), "", "## F1 per group", "",
        "| Model | " + " | ".join(GROUP_TEXT[g] for g in groups) + " |", "|---|" + "---:|" * len(groups),
        *(f"| {r['model']} | " + " | ".join(f"{r['groups'][g]:.3f}" for g in groups) + " |" for r in rows), "",
        "## Runs", "", "| Model | Run | In GPU memory |", "|---|---|---:|",
        *(f"| {m['model']} | `{m['run_id']}` | {percent(m['gpu_share'])} |" for m in comparison["models"]), "",
    ]
    return "\n".join(lines)
