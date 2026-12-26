"""Reports for the explanation benchmark notebooks, in the shared notebook report style."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from ...paths import relative_to_notebooks
from ...presentation import render_report
from .cases import PARTS

RUN_EYEBROW = "NeSy-X · Explanation benchmark 01"
COMPARE_EYEBROW = "NeSy-X · Explanation benchmark 02"
KIND_TEXT = {
    "unusable": "No complete text",
    "status": "Status of the UQM not stated",
    "leading": "Leading disease not named",
    "ruled_out": "Ruled-out disease left out",
    "question": "First question left out",
    "added": "Disease or symptom added that is not in the input",
    "reversed": "Misunderstanding told the wrong way round",
    "numbers": "Scores or percentages written",
    "rating": "Reasons rated by importance",
    "internal": "Internal terms used",
}


def _column(key: str, label: str, fmt: str = "text", **extra) -> dict:
    return {"key": key, "label": label, "format": fmt, **extra}


def _join(values: list[str]) -> str:
    return ", ".join(values) or "—"


def cases_html(cases: list[dict], part: str) -> str:
    """How many cases are used and what the LLM is told in them, with one example per status."""
    counts = Counter(case["status"] for case in cases)
    rows = []
    for status in sorted(counts):
        brief = next(case for case in cases if case["status"] == status)["brief"]
        rows.append({"status": status, "cases": counts[status], "has": _join(brief["patient"]["has"]),
                     "leading": _join([d["disease"] for d in brief["leading_diseases"]]),
                     "doubt": " ".join(brief["reasons_for_doubt"]) or "—"})
    return render_report(eyebrow=RUN_EYEBROW, title="Which cases are used?", cards=[
        {"label": "Cases from", "value": PARTS[part], "tone": "selected"},
        {"label": "Cases", "value": len(cases), "format": "integer"},
    ], tables=[{"title": "Cases by the status set by the UQM", "rows": rows, "columns": [
        _column("status", "Status", nowrap=True), _column("cases", "Cases", "integer"),
        _column("has", "Example: the patient has"), _column("leading", "Leading disease"),
        _column("doubt", "Reasons for doubt")]}], notes=[])


def readiness_html(models: list[str], installed: list[str]) -> str:
    """Which of the listed models are downloaded, and the command for the missing ones."""
    present = {name.lower() for name in installed}
    rows = [{"model": m, "status": "Ready" if m.lower() in present else "Not downloaded",
             "command": "—" if m.lower() in present else f"ollama pull {m}"} for m in models]
    return render_report(eyebrow=RUN_EYEBROW, title="Are the models downloaded?", cards=[], tables=[
        {"title": "Models", "rows": rows, "columns": [
            _column("model", "Model"), _column("status", "Status"), _column("command", "Command")]}], notes=[])


def runs_html(saved: list[tuple[dict, Path]]) -> str:
    """Whether the runs succeeded, how fast they were and where they were saved."""
    rows = [{"model": run["model"]["name"], "gpu": run["gpu_share"], "cases": len(run["texts"]),
             "usable": sum(t["text"] is not None for t in run["texts"]),
             "share": sum(t["text"] is not None for t in run["texts"]) / len(run["texts"]),
             "seconds": sum(t["seconds"] for t in run["texts"]) / len(run["texts"]),
             "path": relative_to_notebooks(path)} for run, path in saved]
    slow = [row["model"] for row in rows if row["gpu"] is not None and row["gpu"] < 0.999]
    return render_report(eyebrow=RUN_EYEBROW, title="Did the runs succeed?", cards=[], tables=[
        {"title": "Saved runs", "rows": rows, "columns": [
            _column("model", "Model"), _column("gpu", "In GPU memory", "percent"),
            _column("seconds", "Seconds per case", "decimal", precision=1),
            _column("share", "Usable texts", "percent", numerator_key="usable", denominator_key="cases"),
            _column("path", "Saved to")]}],
        notes=[f"Not entirely in GPU memory: {', '.join(slow)}. The texts are valid, but the time per case is not "
               "comparable."] if slow else [])


def _rows(comparison: dict) -> list[dict]:
    rows = []
    for model in comparison["models"]:
        first, behind = model is comparison["models"][0], model["behind_first"]
        low, high = model["first_interval"]
        rows.append({
            "model": model["model"], "is_first": first, "cases": model["cases"],
            "seconds": model["seconds_per_case"], **model["outcomes"], "share": model["outcomes"]["first"] / model["cases"],
            "passed": model["passed"], "passed_share": model["passed"] / model["cases"],
            "interval": f"{low:.0%} to {high:.0%}",
            "behind": "—" if first else "{:.0f} points ({:.0f} to {:.0f})".format(
                *(100 * value for value in (behind["mean"], *behind["interval"]))),
            "verdict": "Highest" if first else "Lower" if model["clearly_behind"] else "Not clearly different",
        })
    return rows


def ranking_html(comparison: dict) -> str:
    """Models by the share of texts that pass at the first attempt."""
    rows = _rows(comparison)
    return render_report(eyebrow=COMPARE_EYEBROW, title="Which model follows the UQM most closely?", cards=[
        {"label": "Cases from", "value": PARTS[comparison["part"]]},
        {"label": "Cases", "value": rows[0]["cases"], "format": "integer"},
        {"label": "Most texts passed at the first attempt", "value": rows[0]["model"], "tone": "selected"},
    ], tables=[
        {"title": "First attempt", "rows": rows, "highlight_key": "is_first", "columns": [
            _column("model", "Model"),
            _column("share", "Passed", "percent", numerator_key="first", denominator_key="cases"),
            _column("interval", "95% interval"), _column("behind", "Behind the first (95% interval)"),
            _column("verdict", "Compared with the first")]},
        {"title": "After correction", "rows": rows, "highlight_key": "is_first", "columns": [
            _column("model", "Model"), _column("first", "Passed at first", "integer"),
            _column("corrected", "Passed after correction", "integer"), _column("failed", "Never passed", "integer"),
            _column("passed_share", "Passed in the end", "percent", numerator_key="passed", denominator_key="cases"),
            _column("seconds", "Seconds per case", "decimal", precision=1)]},
    ], notes=[])


def _problem_rows(comparison: dict, key: str) -> list[dict]:
    models = comparison["models"]
    return [{"kind": text, **{m["model"]: m[key][kind] for m in models}} for kind, text in KIND_TEXT.items()
            if any(m[key][kind] for m in models)]


def problems_html(comparison: dict) -> str:
    """What the checks found in the first and in the final texts."""
    columns = [_column("kind", "Problem"), *(_column(m["model"], m["model"], "integer") for m in comparison["models"])]
    return render_report(eyebrow=COMPARE_EYEBROW, title="What goes wrong?", cards=[], tables=[
        {"title": title, "rows": _problem_rows(comparison, key), "columns": columns}
        for title, key in (("Texts with the problem, first attempt", "first_problems"),
                           ("Texts with the problem, after correction", "final_problems"))], notes=[])


def statuses_html(comparison: dict) -> str:
    """Texts that passed at the first attempt, for every status."""
    statuses = comparison["models"][0]["statuses"]
    rows = [{"model": m["model"], "is_first": m is comparison["models"][0],
             **{f"{s}_{k}": v for s, figures in m["statuses"].items() for k, v in figures.items()},
             **{s: figures["first"] / figures["cases"] for s, figures in m["statuses"].items()}}
            for m in comparison["models"]]
    return render_report(eyebrow=COMPARE_EYEBROW, title="Which results are difficult to explain?", cards=[], tables=[
        {"title": "Passed at the first attempt, by status", "rows": rows, "highlight_key": "is_first", "columns": [
            _column("model", "Model"),
            *(_column(s, s, "percent", numerator_key=f"{s}_first", denominator_key=f"{s}_cases")
              for s in statuses)]}], notes=[])


def examples_html(comparison: dict, model: str) -> str:
    """Every text of one model that did not pass at the first attempt, and what was found in it."""
    scores = next(m for m in comparison["models"] if m["model"] == model)["scores"]
    outcome = {"corrected": "Corrected", "failed": "Never passed"}
    rows = [{"id": s["id"], "status": s["status"], "problems": " ".join(s["first_problems"]),
             "outcome": outcome[s["outcome"]], "left": " ".join(s["final_problems"]) or "—"}
            for s in scores if s["outcome"] != "first"]
    return render_report(eyebrow=COMPARE_EYEBROW, title=f"Where does {model} fail?", cards=[
        {"label": "Texts that passed at the first attempt", "value": len(scores) - len(rows), "format": "integer"},
        {"label": "Texts with a problem", "value": len(rows), "format": "integer"},
    ], tables=[{"title": "Problems at the first attempt", "rows": rows, "columns": [
        _column("id", "Case"), _column("status", "Status", nowrap=True), _column("problems", "Problems"),
        _column("outcome", "Outcome", nowrap=True), _column("left", "Problems left at the end")]}], notes=[])


def saved_html(folder: Path) -> str:
    """Where the comparison was saved."""
    rows = [{"file": path.name, "path": relative_to_notebooks(path)} for path in sorted(folder.iterdir())]
    return render_report(eyebrow=COMPARE_EYEBROW, title="What is saved?", cards=[], tables=[
        {"title": "Files", "rows": rows, "columns": [_column("file", "File"), _column("path", "Path")]}], notes=[])


def comparison_markdown(comparison: dict) -> str:
    """The comparison as a Markdown document."""
    rows, models = _rows(comparison), comparison["models"]
    names, statuses = [m["model"] for m in models], list(models[0]["statuses"])

    def problems(title: str, key: str) -> list[str]:
        return [f"## {title}", "", "| Problem | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names),
                *(f"| {r['kind']} | " + " | ".join(str(r[name]) for name in names) + " |"
                  for r in _problem_rows(comparison, key)), ""]

    return "\n".join([
        "# Explanation: comparison of models", "",
        f"Run `{comparison['run_id']}` · {PARTS[comparison['part']]} · {rows[0]['cases']} cases · "
        f"cases fingerprint `{comparison['cases_sha256'][:12]}`", "",
        "| Model | Passed at the first attempt | 95% interval | Behind the first | Compared with the first |",
        "|---|---:|---|---|---|",
        *(f"| {r['model']} | {r['first']} / {r['cases']} ({r['share']:.1%}) | {r['interval']} | {r['behind']} | "
          f"{r['verdict']} |" for r in rows), "",
        "## After correction", "",
        "| Model | Passed at first | Passed after correction | Never passed | Seconds per case |",
        "|---|---:|---:|---:|---:|",
        *(f"| {r['model']} | {r['first']} | {r['corrected']} | {r['failed']} | {r['seconds']:.1f} |" for r in rows), "",
        *problems("Problems at the first attempt", "first_problems"),
        *problems("Problems after correction", "final_problems"),
        "## Passed at the first attempt, by status", "",
        "| Model | " + " | ".join(statuses) + " |", "|---|" + "---:|" * len(statuses),
        *(f"| {m['model']} | " + " | ".join(f"{m['statuses'][s]['first']} / {m['statuses'][s]['cases']}"
                                            for s in statuses) + " |" for m in models), "",
        "## Runs", "", "| Model | Run | In GPU memory |", "|---|---|---:|",
        *(f"| {m['model']} | `{m['run_id']}` | " + ("—" if m["gpu_share"] is None else f"{m['gpu_share']:.0%}") + " |"
          for m in models), ""])
