"""Build the explanation cases from the development part of the UQM benchmark.

Every case is one brief: the conclusions of the UQM as the LLM receives them. For each
of the four statuses the same number of cases is chosen, and within a status the
combinations of reasons take turns, so that rare reasons are represented too. Every
case has a different target disease, in both sets together. The test part of the
UQM benchmark is not used.

Run from the ``notebooks`` directory: ``python -m shared.explanation.benchmark.build``
"""

from __future__ import annotations

import random
from collections import defaultdict
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone

from ... import paths, uqm
from ...files import json_hash, read_json, sha256_file, write_json
from ...uqm.benchmark.runner import Evaluator, load_config, load_mapping_run
from ...uqm.policy import load_policy
from ..brief import build_brief
from ..checks import build_vocabulary
from .cases import DISEASES_FILE, MANIFEST_FILE, PARTS

SEED = 20261225
PER_STATUS = {"selection": 15, "reading": 5}
UQM_CONFIG = "e5-large-baseline.json"


def choose(candidates: Iterable[Mapping], *, per_status: int, seed: int = SEED) -> dict[str, list[Mapping]]:
    """Choose ``per_status`` candidates of every status, alternating between the combinations of reasons.

    A candidate has ``status``, ``reasons``, ``target`` and ``brief``. No target disease and
    no brief is used twice. Raises ValueError when a status has too few candidates.
    """
    queues: dict[str, dict[tuple, list]] = defaultdict(lambda: defaultdict(list))
    for candidate in candidates:
        queues[candidate["status"]][tuple(candidate["reasons"])].append(candidate)
    order = random.Random(seed)
    chosen, targets, briefs = {}, set(), set()
    # The status with the fewest target diseases chooses first.
    for status in sorted(queues, key=lambda s: (len({c["target"] for q in queues[s].values() for c in q}), s)):
        groups = [queues[status][reasons] for reasons in sorted(queues[status])]
        for group in groups:
            order.shuffle(group)
        order.shuffle(groups)
        picked: list[Mapping] = []
        while len(picked) < per_status:
            before = len(picked)
            for group in groups:
                while group and len(picked) < per_status:
                    candidate = group.pop()
                    brief = json_hash(candidate["brief"])
                    if candidate["target"] not in targets and brief not in briefs:
                        targets.add(candidate["target"])
                        briefs.add(brief)
                        picked.append(candidate)
                        break
            if len(picked) == before:
                raise ValueError(f"Only {before} different cases with the status {status}.")
        chosen[status] = picked
    return chosen


def divide(chosen: Mapping[str, list], per_status: Mapping[str, int]) -> dict[str, list]:
    """Give every set its number of cases of each status, spread evenly over the order of choosing."""
    parts: dict[str, list] = {part: [] for part in per_status}
    step = sum(per_status.values()) // per_status["reading"]
    for status in sorted(chosen):
        for position, candidate in enumerate(chosen[status]):
            parts["reading" if position % step == step - 1 else "selection"].append(candidate)
    return parts


def main() -> None:
    """Write both sets, the list of diseases and the manifest."""
    folder, benchmark = paths.EXPLANATION_BENCHMARK_DIR / "datasets", paths.UQM_BENCHMARK_DIR
    snapshot_path = paths.INFERENCE_BENCHMARK_DIR / "datasets" / "disease-profiles.json"
    uqm_manifest = read_json(benchmark / "datasets" / "dataset-manifest.json")
    if sha256_file(benchmark / "datasets" / "uqm-cases.json") != uqm_manifest["files"]["uqm-cases.json"]:
        raise ValueError("uqm-cases.json differs from its manifest; run notebook 00 of the UQM benchmark.")
    config, policy, snapshot = load_config(benchmark / "configs" / UQM_CONFIG), load_policy(), read_json(snapshot_path)
    run, run_sha256 = load_mapping_run(paths.MAPPING_BENCHMARK_DIR, config,
                                       mapping_dataset_sha256=uqm_manifest["sources"]["mapping_dataset_sha256"])
    evaluator, candidates = Evaluator(snapshot, run, config, policy), []
    for case in read_json(benchmark / "datasets" / "uqm-cases.json")["cases"]:
        if case["split"] != "development":
            continue
        trace, inference = evaluator.documents(case)
        result = uqm.assess(trace, inference, policy=policy)
        candidates.append({
            "uqm_case": case["id"], "target": case["target_uri"], "status": result["status_label"],
            "reasons": sorted({reason["id"] for reason in result["reasons"]}),
            "brief": build_brief(inference, result), "vocabulary": sorted(build_vocabulary(inference)),
        })
    parts = divide(choose(candidates, per_status=sum(PER_STATUS.values())), PER_STATUS)
    files = {}
    for part, cases in parts.items():
        random.Random(SEED).shuffle(cases)
        records = [{"id": f"{part[0].upper()}{number:03d}", **{k: v for k, v in case.items() if k != "target"}}
                   for number, case in enumerate(cases, 1)]
        files[f"{part}-cases.json"] = records
    files[DISEASES_FILE] = sorted({disease["label"].lower() for disease in snapshot["diseases"]})
    for name, value in files.items():
        write_json(folder / name, value)
    write_json(folder / MANIFEST_FILE, {
        "created_at": datetime.now(timezone.utc).isoformat(), "seed": SEED, "cases_per_status": PER_STATUS,
        "sources": {
            "uqm_cases_sha256": uqm_manifest["files"]["uqm-cases.json"], "uqm_part": "development",
            "uqm_policy": policy["version"], "mapping_run": config["mapping_run"], "mapping_run_sha256": run_sha256,
            "disease_profiles_sha256": sha256_file(snapshot_path),
        },
        "files": {name: sha256_file(folder / name) for name in files},
    })
    print({PARTS[part]: len(cases) for part, cases in parts.items()}, "->", paths.relative_to_notebooks(folder))


if __name__ == "__main__":
    main()
