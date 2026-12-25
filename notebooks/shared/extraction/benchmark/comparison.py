"""Comparison of models on the same cases, with the uncertainty that comes from the choice of cases."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ...files import export_id, write_json
from .scoring import SCORING_VERSION, Terms, score_run, summarise

SCHEMA_VERSION = "symptom-extraction-comparison-v1"
PROMPTS_SCHEMA_VERSION = "symptom-extraction-prompt-comparison-v3"
RESAMPLES = 10_000
SEED = 0
# Pairs of prompts that differ in one thing only: what is added, from which prompt to which.
PROMPT_EFFECTS = (
    ("Revised rules, no examples", "thesis-0", "revised-0"),
    ("Revised rules, ten examples", "thesis-10", "revised-10"),
    ("Ten examples, thesis rules", "thesis-0", "thesis-10"),
    ("Ten examples, revised rules", "revised-0", "revised-10"),
    ("Rule and two examples: only the patient, only now", "thesis-10", "extended-12"),
)


def compare(cases: list[dict], runs: list[dict], accepted_terms: dict, *, part: str, cases_sha256: str) -> dict:
    """Score all runs and order the models by mean F1.

    Intervals are 95% bootstrap intervals over cases. ``behind_first`` is the
    difference between the first model and this one on the same cases; when its
    interval contains zero, the cases do not show that the first model is better.
    """
    if not runs:
        raise ValueError(f"There are no saved runs for the {part} part. Run notebook 01 first.")
    if len({run["model"]["name"] for run in runs}) != len(runs):
        raise ValueError("Every model may appear only once in a comparison.")
    terms = Terms(accepted_terms)
    scored = [(run, score_run(cases, run, terms)) for run in runs]
    values = {run["model"]["name"]: np.array([s["f1"] for s in scores]) for run, scores in scored}
    sample = np.random.default_rng(SEED).integers(0, len(cases), size=(RESAMPLES, len(cases)))
    interval = lambda x: [float(v) for v in np.percentile(x[sample].mean(axis=1), [2.5, 97.5])]
    scored.sort(key=lambda item: (-values[item[0]["model"]["name"]].mean(), item[0]["model"]["name"]))
    first = values[scored[0][0]["model"]["name"]]
    models = []
    for run, scores in scored:
        own = values[run["model"]["name"]]
        difference = {"mean": float((first - own).mean()), "interval": interval(first - own)}
        models.append({
            "model": run["model"]["name"], "run_id": run["run_id"],
            "gpu_share": run["gpu_share"], **summarise(scores), "f1_interval": interval(own),
            "behind_first": difference,
            "clearly_behind": difference["interval"][0] > 0,
            "scores": scores,
        })
    return {
        "schema_version": SCHEMA_VERSION, "run_id": export_id(),
        "created_at": datetime.now(timezone.utc).isoformat(), "part": part, "cases_sha256": cases_sha256,
        "scoring_version": SCORING_VERSION, "bootstrap": {"resamples": RESAMPLES, "seed": SEED}, "models": models,
    }


def compare_prompts(cases: list[dict], runs_by_prompt: dict[str, list[dict]], accepted_terms: dict, *,
                    part: str, cases_sha256: str) -> dict:
    """Compare versions of the prompt, for every model that was run with all of them.

    ``change`` is the difference from the first version, for the same models and
    cases. ``prompts`` holds the average over the models, ``rows`` every model and
    ``effects`` the average change between the prompts of ``PROMPT_EFFECTS``.
    """
    names = set.intersection(*({run["model"]["name"] for run in runs} for runs in runs_by_prompt.values()))
    if not names:
        raise ValueError(f"No model has saved runs with every prompt: {', '.join(runs_by_prompt)}. Run notebook 01 first.")
    terms, first = Terms(accepted_terms), next(iter(runs_by_prompt))
    sample = np.random.default_rng(SEED).integers(0, len(cases), size=(RESAMPLES, len(cases)))
    interval = lambda x: [float(v) for v in np.percentile(x[sample].mean(axis=1), [2.5, 97.5])]

    def figures(values: dict[str, np.ndarray], prompt: str) -> dict:
        change = values[prompt] - values[first]
        return {"f1": float(values[prompt].mean()), "f1_interval": interval(values[prompt]),
                "change": None if prompt == first else {"mean": float(change.mean()), "interval": interval(change)}}

    rows, by_model = [], []
    for name in sorted(names):
        scores = {prompt: score_run(cases, next(r for r in runs if r["model"]["name"] == name), terms)
                  for prompt, runs in runs_by_prompt.items()}
        by_model.append({prompt: np.array([s["f1"] for s in items]) for prompt, items in scores.items()})
        rows += [{"model": name, "prompt": prompt, **summarise(scores[prompt]), **figures(by_model[-1], prompt)}
                 for prompt in runs_by_prompt]
    average = {prompt: np.mean([values[prompt] for values in by_model], axis=0) for prompt in runs_by_prompt}
    members = {group: [case["group"] == group for case in cases] for group in dict.fromkeys(c["group"] for c in cases)}
    groups = lambda prompt: {group: float(average[prompt][chosen].mean()) for group, chosen in members.items()}
    effects = [{"added": added, "from": old, "to": new, "mean": float((average[new] - average[old]).mean()),
                "interval": interval(average[new] - average[old])}
               for added, old, new in PROMPT_EFFECTS if {old, new} <= set(average)]
    return {
        "schema_version": PROMPTS_SCHEMA_VERSION, "run_id": export_id(),
        "created_at": datetime.now(timezone.utc).isoformat(), "part": part, "cases_sha256": cases_sha256,
        "scoring_version": SCORING_VERSION, "bootstrap": {"resamples": RESAMPLES, "seed": SEED},
        "prompts": [{"prompt": prompt, "models": len(names), **figures(average, prompt), "groups": groups(prompt)}
                    for prompt in runs_by_prompt],
        "effects": effects, "rows": rows,
    }


def save_comparison(comparisons_dir: str | Path, comparison: dict) -> Path:
    """Write ``comparison.json`` and ``comparison.md`` to ``<part>/<run_id>/`` and return the folder."""
    from .report import comparison_markdown

    folder = _new_folder(comparisons_dir, comparison)
    write_json(folder / "comparison.json", comparison)
    (folder / "comparison.md").write_text(comparison_markdown(comparison), encoding="utf-8")
    return folder


def save_prompt_comparison(comparisons_dir: str | Path, comparison: dict) -> Path:
    """Write ``prompt-comparison.json`` and ``prompt-comparison.md`` to ``<part>/<run_id>/``."""
    from .report import prompts_markdown

    folder = _new_folder(comparisons_dir, comparison)
    write_json(folder / "prompt-comparison.json", comparison)
    (folder / "prompt-comparison.md").write_text(prompts_markdown(comparison), encoding="utf-8")
    return folder


def _new_folder(comparisons_dir: str | Path, comparison: dict) -> Path:
    folder = Path(comparisons_dir) / comparison["part"] / comparison["run_id"]
    if folder.exists():
        raise FileExistsError(f"{folder} already exists.")
    return folder


def unmatched_wordings(comparison: dict, cases: list[dict]) -> list[dict]:
    """Return every extracted wording that was not expected, pooled over the models and without their names.

    Reading this list shows whether a correct wording is missing from the
    accepted terms; hiding the models keeps that decision impartial.
    """
    pooled: dict[tuple, set] = {}
    for model in comparison["models"]:
        for score in model["scores"]:
            for polarity in ("present", "absent"):
                pooled.setdefault((score["id"], polarity), set()).update(score[f"{polarity}_extra"])
    return [{"id": case["id"], "text": case["text"], "polarity": polarity, "expected": case[polarity],
             "wordings": sorted(pooled[case["id"], polarity])}
            for case in cases for polarity in ("present", "absent") if pooled.get((case["id"], polarity))]
