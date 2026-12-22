"""Run UQM benchmark cases through mapping, inference and the UQM, as the pipeline would.

For each case:

1. **Mapping** — each expression takes the saved decision of the configured
   semantic-mapping run: the best candidate is accepted when its similarity
   reaches the polarity threshold. The records follow the pipeline mapping trace.
2. **Inference** — the accepted concepts are scored on the frozen snapshot with
   :mod:`shared.inference.scoring`, as in pipeline notebook 03.
3. **UQM** — :func:`shared.uqm.assess` gives the status, reasons and checks.
4. **Answer** — compared with the known target disease (see :data:`ANSWERS`).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping
from pathlib import Path

from ...files import read_json, sha256_file
from ...inference.scoring import annotate_ranks, score_profiles
from ..assessment import assess
from ..documents import INFERENCE_SCHEMA, TRACE_SCHEMA

# correct: the target alone ranks first; tied: it shares the top score;
# wrong: another disease leads; no_answer: no disease is suggested.
ANSWERS = ("correct", "tied", "wrong", "no_answer")
MAPPING_RESULTS_FILE = "semantic-mapping-results.json"


def load_config(path: str | Path) -> dict:
    """Load a UQM benchmark configuration and validate its fields."""
    config = read_json(path)
    thresholds = config.get("mapping_thresholds", {})
    if set(thresholds) != {"present", "absent"} or not all(0 < v <= 1 for v in thresholds.values()):
        raise ValueError("mapping_thresholds must give a value in (0, 1] for present and absent.")
    if type(config.get("min_match")) is not int or config["min_match"] < 1:
        raise ValueError("min_match must be a positive integer.")
    return config


def load_mapping_run(mapping_benchmark_dir: str | Path, config: Mapping, *,
                     mapping_dataset_sha256: str) -> tuple[dict, str]:
    """Load the configured mapping run and verify it belongs to the mapping dataset of the cases.

    Returns the run and the SHA-256 of its file.
    """
    path = (Path(mapping_benchmark_dir) / "results" / config["mapping_config"] / config["mapping_run"]
            / MAPPING_RESULTS_FILE)
    run = read_json(path)
    if run["config_name"] != config["mapping_config"] or run["run_id"] != config["mapping_run"]:
        raise ValueError("The mapping run file does not match the configuration.")
    if run["test_file_sha256"] != mapping_dataset_sha256:
        raise ValueError("The mapping run was made on a different version of the mapping dataset.")
    return run, sha256_file(path)


class Evaluator:
    """Evaluate cases against one snapshot, mapping run and UQM policy; inference results are cached."""

    def __init__(self, snapshot: Mapping, mapping_run: Mapping, config: Mapping, policy: Mapping):
        self.profiles = {d["uri"]: {"label": d["label"], "symptoms": list(d["symptoms"])} for d in snapshot["diseases"]}
        self.weights = {s["uri"]: s["weight"] for s in snapshot["symptoms"]}
        self.labels = {s["uri"]: s["label"] for s in snapshot["symptoms"]}
        self.disease_counts = Counter(s for profile in self.profiles.values() for s in profile["symptoms"])
        self.mapping_run, self.config, self.policy = mapping_run, config, policy
        self._rankings: dict[tuple, tuple[list, list]] = {}

    def documents(self, case: Mapping) -> tuple[dict, dict]:
        """The mapping trace and inference result that the pipeline would produce for this case."""
        matches = ([self._match(e, "present") for e in case["present"]]
                   + [self._match(e, "absent") for e in case["absent"]])
        present, absent = _accepted(matches, "present"), _accepted(matches, "absent")
        included, excluded = self._rank(tuple(sorted(present)), tuple(sorted(absent)))
        trace = {"schema_version": TRACE_SCHEMA, "case_id": case["id"], "matches": matches,
                 "conflicting_uris": sorted(set(present) & set(absent))}
        inference = {
            "schema_version": INFERENCE_SCHEMA, "case_id": case["id"],
            "mapping": {"mapping_sha256": "benchmark"},
            "inference": {"query_sha256": "benchmark", "min_match": self.config["min_match"]},
            "inputs": {"present_symptoms": list(present.values()), "absent_symptoms": list(absent.values())},
            "knowledge": {
                "symptom_disease_counts": {uri: self.disease_counts[uri] for uri in {**present, **absent}},
                "symptom_weights": {c["label"]: self.weights.get(c["uri"]) for m in matches for c in m["candidates"]},
            },
            "included": included, "excluded": excluded,
        }
        return trace, inference

    def evaluate(self, case: Mapping) -> dict:
        """Run one case and return a compact record of the mapping, the answer and the UQM result."""
        trace, inference = self.documents(case)
        result = assess(trace, inference, policy=self.policy)
        leaders = {d["uri"] for d in inference["included"] if d["rank_best"] == 1}
        matches = trace["matches"]
        return {
            "id": case["id"], "split": case["split"], "weight": case["weight"],
            "wording": case["wording"], "completeness": case["completeness"], "absent_variant": case["absent_variant"],
            "target_uri": case["target_uri"], "answer": _answer(case["target_uri"], leaders),
            "target_position": _target_position(case["target_uri"], inference),
            "leading": sorted(leaders), "status": result["status"],
            "reasons": [[r["id"], r["severity"]] for r in result["reasons"]],
            "checks": {c["check"]: c["result"] for c in result["checks"]},
            "mapping": {
                "expressions": len(matches),
                "abstained": sum(m["decision"] != "accepted" for m in matches),
                "misread": sum(m["decision"] == "accepted" and m["mapped_uri"] != m["reference_uri"] for m in matches),
            },
        }

    def _match(self, expression: Mapping, kind: str) -> dict:
        """One mapping-trace record, decided with the polarity threshold from the saved candidates."""
        candidates = self.mapping_run["matches"][expression["mapping_case"]][0]["candidates"]
        best, threshold = candidates[0], self.config["mapping_thresholds"][kind]
        return {
            "input_symptom": expression["text"], "kind": kind,
            "mapped_symptom": best["label"], "mapped_uri": best["uri"], "similarity": best["similarity"],
            "applied_threshold": threshold,
            "decision": "accepted" if best["similarity"] >= threshold else "abstained",
            "mapping_margin": best["similarity"] - candidates[1]["similarity"] if len(candidates) > 1 else None,
            "candidates": candidates, "reference_uri": expression["uri"],
        }

    def _rank(self, present: tuple, absent: tuple) -> tuple[list, list]:
        """Included and excluded diseases for accepted concept URIs, with labels as in notebook 03."""
        key = (present, absent)
        if key not in self._rankings:
            records = score_profiles(self.profiles, self.weights, present, absent, min_match=self.config["min_match"])
            for record in records:
                for field in ("matched_symptoms", "missing_symptoms", "blocking_symptoms"):
                    record[field] = [self.labels[s] for s in record[field]]
            self._rankings[key] = (annotate_ranks([r for r in records if r["passed_filter"]]),
                                   annotate_ranks([r for r in records if not r["passed_filter"]]))
        return self._rankings[key]


def evaluate_cases(evaluator: Evaluator, cases: list[Mapping], *, split: str,
                   progress: Callable[[int, int], None] | None = None) -> list[dict]:
    """Evaluate every case of one development/test part, reporting progress every 1000 cases."""
    selected = [c for c in cases if c["split"] == split]
    records = []
    for index, case in enumerate(selected, 1):
        records.append(evaluator.evaluate(case))
        if progress and (index % 1000 == 0 or index == len(selected)):
            progress(index, len(selected))
    return records


def _accepted(matches: list[dict], kind: str) -> dict[str, str]:
    """Accepted concepts of one polarity: URI -> label."""
    return {m["mapped_uri"]: m["mapped_symptom"] for m in matches if m["kind"] == kind and m["decision"] == "accepted"}


def _answer(target: str, leaders: set[str]) -> str:
    if not leaders:
        return "no_answer"
    if target not in leaders:
        return "wrong"
    return "correct" if len(leaders) == 1 else "tied"


def _target_position(target: str, inference: Mapping) -> str:
    """The target's rank (interval), or 'excluded' / 'not ranked'."""
    for disease in inference["included"]:
        if disease["uri"] == target:
            if disease["tie_size"] > 1:
                return f"{disease['rank_best']}–{disease['rank_worst']}"
            return str(disease["rank_best"])
    if any(disease["uri"] == target for disease in inference["excluded"]):
        return "excluded"
    return "not ranked"
