"""Evaluate disease ranking on snapshot scenarios, with explicit ties and abstention.

The query does not define the order of diseases with equal scores. Each target
therefore receives a rank interval: ``rank_best`` (ties resolved in its favour)
and ``rank_worst`` (ties resolved against it). Top-k is recorded as a lower
bound (``pessimistic``: in the first k for every order of tied diseases), an
upper bound (``optimistic``: in the first k for at least one order) and the
average over random orders (``expected``). Case outcomes separate a unique
correct top-1, a tied top group, a lower rank, a target that was not ranked,
and cases with no candidate at all (insufficient evidence).

Summaries are weighted by each case's ``weight`` (default 1), so a disease
with several test cases counts as much as a disease with one.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from ...files import export_id, fingerprint_sources, json_hash, read_json, write_json
from ..graph import query_sha256
from ..scoring import annotate_ranks, score_profiles

OUTCOMES = ("correct_unique", "indistinguishable_top", "outranked", "not_ranked", "no_candidates")
BOUNDS = ("pessimistic", "expected", "optimistic")
CONFIG_KEYS = {"name", "min_match", "hit_ks", "record_top_n",
               "exclusion_min_shared_symptoms", "exclusion_max_cases_per_disease"}
IMPLEMENTATION_FILES = (
    "files.py", "inference/scoring.py", "inference/graph.py", "inference/queries/disease-inference.cyp",
    "inference/benchmark/__init__.py", "inference/benchmark/snapshot.py", "inference/benchmark/scenarios.py",
    "inference/benchmark/evaluation.py", "inference/benchmark/report.py",
)


def load_config(path: str | Path) -> dict:
    """Load and validate an inference benchmark configuration."""
    config = read_json(path)
    if set(config) != CONFIG_KEYS:
        raise ValueError(f"Configuration keys must be exactly {sorted(CONFIG_KEYS)}.")
    for key in ("min_match", "record_top_n", "exclusion_min_shared_symptoms", "exclusion_max_cases_per_disease"):
        if type(config[key]) is not int or config[key] < 1:
            raise ValueError(f"{key} must be a positive integer.")
    if not config["hit_ks"] or any(type(k) is not int or k < 1 for k in config["hit_ks"]):
        raise ValueError("hit_ks must be a non-empty list of positive integers.")
    return config


def _hit(target: dict | None, k: int) -> dict:
    if target is None or target["rank_best"] > k:
        return {"optimistic": 0, "pessimistic": 0, "expected": 0.0}
    if target["rank_worst"] <= k:
        return {"optimistic": 1, "pessimistic": 1, "expected": 1.0}
    return {"optimistic": 1, "pessimistic": 0,
            "expected": (k - target["rank_best"] + 1) / target["tie_size"]}


def evaluate_ranking_case(records: list[dict], case: dict, *, ks, top_n: int) -> dict:
    """Classify one case and record its rank interval and top candidates."""
    included = annotate_ranks([r for r in records if r["passed_filter"]])
    target = next((c for c in included if c["uri"] == case["target_uri"]), None)
    if not included:
        outcome = "no_candidates"
    elif target is None:
        outcome = "not_ranked"
    elif target["rank_best"] == 1:
        outcome = "correct_unique" if target["tie_size"] == 1 else "indistinguishable_top"
    else:
        outcome = "outranked"
    return {
        "id": case["id"], "target_uri": case["target_uri"], "target_label": case["target_label"],
        "present": case["present"], "dropped": case.get("dropped", []), "weight": case.get("weight", 1.0),
        "outcome": outcome,
        "rank_best": target["rank_best"] if target else None,
        "rank_worst": target["rank_worst"] if target else None,
        "tie_size": target["tie_size"] if target else None,
        "candidate_count": len(included),
        "excluded_count": sum(not r["passed_filter"] for r in records),
        "hits": {str(k): _hit(target, k) for k in ks},
        "top": [{key: c[key] for key in ("uri", "disease", "normalized_score", "total_score", "match_count",
                                         "total_symptom_count", "rank_best", "rank_worst", "tie_size")}
                for c in included[:top_n]],
    }


def evaluate_ranking(profiles: dict, weights: dict, cases: list[dict], config: dict) -> dict:
    """Score every case and summarize outcomes and Top-k bounds with equal weight per disease.

    ``outcomes`` and ``hits`` hold weighted counts (numbers of diseases, possibly
    fractional); the ``*_rate`` values divide them by the number of diseases.
    """
    results = [evaluate_ranking_case(
        score_profiles(profiles, weights, c["present"], c["absent"], min_match=config["min_match"]),
        c, ks=config["hit_ks"], top_n=config["record_top_n"]) for c in cases]
    diseases = len({r["target_uri"] for r in results})
    outcomes = defaultdict(float)
    for r in results:
        outcomes[r["outcome"]] += r["weight"]
    hits = {}
    for k in config["hit_ks"]:
        sums = {bound: sum(r["hits"][str(k)][bound] * r["weight"] for r in results) for bound in BOUNDS}
        hits[str(k)] = {**sums, **{f"{bound}_rate": sums[bound] / diseases if diseases else None for bound in BOUNDS}}
    return {"summary": {
        "diseases": diseases, "cases": len(results),
        "outcomes": {o: outcomes.get(o, 0.0) for o in OUTCOMES},
        "outcome_rates": {o: outcomes.get(o, 0.0) / diseases if diseases else None for o in OUTCOMES},
        "hits": hits,
    }, "cases": results}


def evaluate_exclusion(profiles: dict, weights: dict, cases: list[dict], config: dict) -> dict:
    """Check that the similar disease is excluded and the target survives."""
    results = []
    for case in cases:
        records = {r["uri"]: r for r in score_profiles(
            profiles, weights, case["present"], case["absent"], min_match=config["min_match"])}
        target, similar = records.get(case["target_uri"]), records.get(case["expected_excluded_uri"])
        excluded = similar is None or not similar["passed_filter"]
        survived = target is not None and target["passed_filter"]
        results.append({"id": case["id"], "target_uri": case["target_uri"],
                        "expected_excluded_uri": case["expected_excluded_uri"], "absent": case["absent"],
                        "shared_count": case["shared_count"], "similar_excluded": excluded,
                        "target_survived": survived, "evaluated": target is not None or similar is not None})
    evaluated = [r for r in results if r["evaluated"]]
    return {"summary": {
        "cases": len(results), "evaluated": len(evaluated),
        "similar_excluded": sum(r["similar_excluded"] for r in evaluated),
        "target_survived": sum(r["target_survived"] for r in evaluated),
        "exclusion_rate": sum(r["similar_excluded"] for r in evaluated) / len(evaluated) if evaluated else None,
        "survival_rate": sum(r["target_survived"] for r in evaluated) / len(evaluated) if evaluated else None,
    }, "cases": results}


def implementation_hashes() -> dict[str, str]:
    """Fingerprints of the source files that determine the results."""
    return fingerprint_sources(IMPLEMENTATION_FILES)


def build_results(config: dict, manifest: dict, ranking: dict, exclusion: dict) -> dict:
    """Assemble a self-describing result document with provenance."""
    return {
        "schema_version": "2.0",
        "benchmark_id": "disease-inference-scenarios-v2",
        "run_id": export_id(),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "config_name": config["name"],
        "configuration": config,
        "configuration_sha256": json_hash(config),
        "snapshot_sha256": manifest["files"]["disease-profiles.json"],
        "pipeline_query_sha256": query_sha256(),
        "implementation_sha256": implementation_hashes(),
        "scenarios": ranking,
        "exclusion": exclusion,
        "notes": [
            "Test cases are derived from the knowledge graph's own disease-symptom links; they measure the ranking "
            "rule under complete or reduced input, not clinical diagnostic accuracy.",
            "In the removal scenarios every symptom (or pair of symptoms) is removed once; each disease counts "
            "equally, so its test cases share one unit of weight.",
            "Tied diseases have identical scores and cannot be distinguished by this model; rank intervals make "
            "that explicit.",
            "No-answer cases are abstentions caused by min_match, not ranking errors.",
            "The exclusion test succeeds by construction and checks the filter logic, not robustness to wrong "
            "absent symptoms.",
        ],
    }


def save_results(benchmark_dir: str | Path, results: dict) -> Path:
    """Write results JSON and Markdown under ``results/<config>/<run_id>/``."""
    from .report import results_markdown

    directory = Path(benchmark_dir) / "results" / results["config_name"] / results["run_id"]
    directory.mkdir(parents=True, exist_ok=False)
    path = directory / "inference-benchmark-results.json"
    write_json(path, results)
    (directory / "results.md").write_text(results_markdown(results), encoding="utf-8")
    return path
