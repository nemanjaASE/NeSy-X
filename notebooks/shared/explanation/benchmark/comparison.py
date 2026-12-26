"""Comparison of models on the same cases, with the uncertainty that comes from the choice of cases."""

from __future__ import annotations

import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ...files import export_id, write_json
from .scoring import OUTCOMES, PROBLEM_KINDS, SCORING_VERSION, score_run

SCHEMA_VERSION = "explanation-comparison-v1"
RESAMPLES = 10_000
SEED = 0


def wilson(successes: int, total: int) -> list[float]:
    """95% Wilson interval of a proportion; unlike a bootstrap interval it stays open at 0% and 100%."""
    z, p = 1.959964, successes / total
    centre, half = p + z * z / (2 * total), z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    return [max(0.0, (centre - half) / (1 + z * z / total)), min(1.0, (centre + half) / (1 + z * z / total))]


def compare(cases: list[dict], runs: list[dict], diseases: list[str], *, part: str, cases_sha256: str) -> dict:
    """Score all runs and order the models by the share of texts that pass at the first attempt.

    The first attempt is compared because later ones are written after the checks have
    named the problems. ``behind_first`` is the difference from the first model on the
    same cases, with a 95% bootstrap interval; when the interval contains zero, the cases
    do not show that the first model is better.
    """
    if not runs:
        raise ValueError(f"There are no saved runs for the {part} part. Run notebook 01 first.")
    if len({run["model"]["name"] for run in runs}) != len(runs):
        raise ValueError("Every model may appear only once in a comparison.")
    models = []
    for run in runs:
        scores = score_run(cases, run, diseases)
        outcomes = Counter(score["outcome"] for score in scores)
        statuses = {status: [s for s in scores if s["status"] == status] for status in dict.fromkeys(
            sorted(s["status"] for s in scores))}
        models.append({
            "model": run["model"]["name"], "run_id": run["run_id"], "gpu_share": run["gpu_share"], "cases": len(cases),
            "outcomes": {outcome: outcomes[outcome] for outcome in OUTCOMES},
            "first_interval": wilson(outcomes["first"], len(cases)),
            "passed": outcomes["first"] + outcomes["corrected"],
            "seconds_per_case": sum(s["seconds"] for s in scores) / len(scores),
            "first_problems": _count(scores, "first_kinds"), "final_problems": _count(scores, "final_kinds"),
            "statuses": {status: {"cases": len(group), "first": sum(s["outcome"] == "first" for s in group)}
                         for status, group in statuses.items()},
            "scores": scores,
        })
    models.sort(key=lambda m: (-m["outcomes"]["first"], -m["passed"], m["model"]))
    sample = np.random.default_rng(SEED).integers(0, len(cases), size=(RESAMPLES, len(cases)))
    values = [np.array([s["outcome"] == "first" for s in m["scores"]], dtype=float) for m in models]
    for model, own in zip(models, values, strict=True):
        difference = values[0] - own
        low, high = np.percentile(difference[sample].mean(axis=1), [2.5, 97.5])
        model["behind_first"] = {"mean": float(difference.mean()), "interval": [float(low), float(high)]}
        model["clearly_behind"] = bool(low > 0)
    return {
        "schema_version": SCHEMA_VERSION, "run_id": export_id(),
        "created_at": datetime.now(timezone.utc).isoformat(), "part": part, "cases_sha256": cases_sha256,
        "scoring_version": SCORING_VERSION, "bootstrap": {"resamples": RESAMPLES, "seed": SEED}, "models": models,
    }


def save_comparison(comparisons_dir: str | Path, comparison: dict) -> Path:
    """Write ``comparison.json`` and ``comparison.md`` to ``<part>/<run_id>/`` and return the folder."""
    from .report import comparison_markdown

    folder = Path(comparisons_dir) / comparison["part"] / comparison["run_id"]
    if folder.exists():
        raise FileExistsError(f"{folder} already exists.")
    write_json(folder / "comparison.json", comparison)
    (folder / "comparison.md").write_text(comparison_markdown(comparison), encoding="utf-8")
    return folder


def _count(scores: list[dict], key: str) -> dict[str, int]:
    counts = Counter(kind for score in scores for kind in score[key])
    return {kind: counts[kind] for kind in PROBLEM_KINDS}
