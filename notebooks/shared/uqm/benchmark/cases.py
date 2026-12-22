"""Build UQM benchmark cases: diseases with a known answer, worded as a patient might.

Every disease with at least ``min_match`` symptoms is a target. Its symptoms are
turned into expressions taken from the semantic-mapping dataset, so the cases
pass through real mapping decisions when they are evaluated:

- ``exact``: the ontology label (an EXACT control expression).
- ``natural``: a SYNONYM or PARAPHRASE expression where one exists, otherwise the label.
- ``typo``: one of the synthetic TYPO spellings of the label.

Each wording is combined with the complete symptom list or with every single
symptom removed once, and with no absent symptom or with one truthful absent
symptom: a symptom of the closest competing disease that the target does not
have. Cases do not depend on any mapping model; which concept an expression maps
to is decided at evaluation time from a mapping benchmark run.

Diseases are split into development and test parts. Diseases with identical
symptom lists always fall into the same part.
"""

from __future__ import annotations

import random
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from ...files import read_json, sha256_bytes, write_json
from ...inference.scoring import score_profiles

DATASET_ID = "uqm-cases-v1"
CASES_FILE = "uqm-cases.json"
MANIFEST_FILE = "dataset-manifest.json"
MAPPING_DATASET_FILE = "symptom-full-test.json"
MAPPING_SPLIT_FILE = "concept-split.json"

WORDINGS = ("exact", "natural", "typo")
COMPLETENESS = {"full": 0, "drop_1": 1}
ABSENT_VARIANTS = ("none", "competitor")
NATURAL_GROUPS = ("SYNONYM", "PARAPHRASE")


# ---------------------------------------------------------------------------
# Sources


def load_mapping_dataset(dataset_dir: str | Path) -> tuple[list[dict], dict, str]:
    """Load the mapping expressions and their development/test assignments.

    Returns ``(cases, assignments, dataset_sha256)``. Raises ValueError when the
    split file was made for a different version of the dataset.
    """
    dataset_dir = Path(dataset_dir)
    raw = (dataset_dir / MAPPING_DATASET_FILE).read_bytes()
    digest = sha256_bytes(raw)
    split = read_json(dataset_dir / MAPPING_SPLIT_FILE)
    if split["dataset_sha256"] != digest:
        raise ValueError("concept-split.json does not belong to this version of the mapping dataset.")
    return read_json(dataset_dir / MAPPING_DATASET_FILE), split["assignments"], digest


def expression_pool(mapping_cases: list[dict], assignments: dict) -> dict[str, dict[str, list[dict]]]:
    """Group mapping expressions by reference URI: ``{uri: {"exact": [...], "natural": [...], "typo": [...]}}``.

    Each expression keeps its mapping case id, text, group and mapping split, so
    evaluation can look up the mapping decision for exactly this expression.
    """
    pool: dict[str, dict[str, list[dict]]] = defaultdict(lambda: {w: [] for w in WORDINGS})
    for case in mapping_cases:
        if case["expected_action"] != "map":
            continue
        wording = ("exact" if case["group"] == "EXACT" else "natural" if case["group"] in NATURAL_GROUPS
                   else "typo" if case["group"] == "TYPO" else None)
        if wording is None:
            continue
        pool[case["expected_uri"]][wording].append({
            "mapping_case": case["id"], "text": case["input_text"], "group": case["group"],
            "mapping_split": assignments.get(case["id"]),
        })
    for options in pool.values():
        for items in options.values():
            items.sort(key=lambda item: item["mapping_case"])
    return dict(pool)


# ---------------------------------------------------------------------------
# Targets, split and competitors


def eligible_diseases(snapshot: dict, *, min_match: int) -> list[dict]:
    """Diseases that can be ranked: at least ``min_match`` symptoms, sorted by URI."""
    return sorted(({"uri": d["uri"], "label": d["label"], "symptoms": sorted(d["symptoms"])}
                   for d in snapshot["diseases"] if len(d["symptoms"]) >= min_match), key=lambda d: d["uri"])


def split_diseases(diseases: list[dict], *, development_fraction: float, seed: int) -> dict[str, str]:
    """Assign each disease to ``development`` or ``test``, keeping identical profiles together.

    Groups of diseases with the same symptom list are shuffled with ``seed`` and
    added to development until it holds ``development_fraction`` of the diseases.
    """
    if not 0 < development_fraction < 1:
        raise ValueError("development_fraction must be between 0 and 1.")
    groups: dict[tuple, list[str]] = defaultdict(list)
    for disease in diseases:
        groups[tuple(disease["symptoms"])].append(disease["uri"])
    ordered = sorted(groups.values())
    random.Random(seed).shuffle(ordered)
    target, assignment, developed = development_fraction * len(diseases), {}, 0
    for members in ordered:
        part = "development" if developed < target else "test"
        developed += len(members) if part == "development" else 0
        assignment.update({uri: part for uri in members})
    return assignment


def closest_competitor(disease: dict, profiles: dict, weights: dict, labels: dict, *, min_match: int) -> dict | None:
    """The best-scoring other disease, given the target's full symptom list, that has a symptom the target lacks.

    Returns the competitor and the most informative (highest IC weight) of its
    symptoms that the target does not have; reporting that symptom as absent is a
    truthful denial that should exclude the competitor. ``None`` when no such
    disease exists.
    """
    own = set(disease["symptoms"])
    for record in score_profiles(profiles, weights, disease["symptoms"], [], min_match=min_match):
        if record["uri"] == disease["uri"]:
            continue
        exclusive = [s for s in profiles[record["uri"]]["symptoms"] if s not in own]
        if exclusive:
            symptom = min(exclusive, key=lambda s: (-(weights.get(s) or 0.0), s))
            return {"uri": record["uri"], "label": record["disease"], "absent_symptom": symptom,
                    "absent_label": labels[symptom]}
    return None


# ---------------------------------------------------------------------------
# Cases


def _choose(pool: dict, uri: str, label: str, wording: str, seed: str) -> dict:
    rng = random.Random(seed)
    options = pool.get(uri, {})
    choices = options.get(wording) or []
    if not choices and wording == "natural":
        choices, wording = options.get("exact") or [], "exact"
    if not choices:
        raise ValueError(f"No {wording} expression for {uri} ({label}).")
    chosen = rng.choice(choices)
    return {"uri": uri, "label": label, "text": chosen["text"], "wording": wording,
            "mapping_case": chosen["mapping_case"], "mapping_group": chosen["group"],
            "mapping_split": chosen["mapping_split"]}


def build_cases(snapshot: dict, pool: dict, *, min_match: int, development_fraction: float, seed: int) -> dict:
    """Create every benchmark case; returns ``{"diseases": [...], "cases": [...]}``.

    Expression choices use a random generator seeded with the case identifier
    and the symptom, so they do not depend on the order in which cases are built.
    A case removing one symptom carries the weight ``1 / number of symptoms``;
    summaries can therefore give every disease equal weight.
    """
    profiles = {d["uri"]: {"label": d["label"], "symptoms": list(d["symptoms"])} for d in snapshot["diseases"]}
    weights = {s["uri"]: s["weight"] for s in snapshot["symptoms"]}
    labels = {s["uri"]: s["label"] for s in snapshot["symptoms"]}
    diseases = eligible_diseases(snapshot, min_match=min_match)
    split = split_diseases(diseases, development_fraction=development_fraction, seed=seed)
    summary, cases = [], []
    for number, disease in enumerate(diseases, 1):
        competitor = closest_competitor(disease, profiles, weights, labels, min_match=min_match)
        summary.append({"uri": disease["uri"], "label": disease["label"], "split": split[disease["uri"]],
                        "symptom_count": len(disease["symptoms"]), "competitor": competitor})
        for completeness, removed in COMPLETENESS.items():
            dropped_sets = [()] if removed == 0 else [(s,) for s in disease["symptoms"]]
            for variant, dropped in enumerate(dropped_sets, 1):
                present = [s for s in disease["symptoms"] if s not in dropped]
                for absent_variant in ABSENT_VARIANTS:
                    if absent_variant == "competitor" and competitor is None:
                        continue
                    absent = [competitor["absent_symptom"]] if absent_variant == "competitor" else []
                    for wording in WORDINGS:
                        case_id = f"{wording}-{completeness}-{absent_variant}-{number:04d}-{variant:02d}"
                        cases.append({
                            "id": case_id, "split": split[disease["uri"]],
                            "target_uri": disease["uri"], "target_label": disease["label"],
                            "wording": wording, "completeness": completeness, "absent_variant": absent_variant,
                            "weight": 1 / len(dropped_sets), "dropped": list(dropped),
                            "present": [_choose(pool, s, labels[s], wording, f"{seed}:{case_id}:{s}")
                                        for s in present],
                            "absent": [_choose(pool, s, labels[s], wording, f"{seed}:{case_id}:{s}")
                                       for s in absent],
                            "competitor": ({"uri": competitor["uri"], "label": competitor["label"]}
                                           if absent_variant == "competitor" else None),
                        })
    return {"diseases": summary, "cases": cases}


def case_statistics(built: dict, snapshot: dict, *, min_match: int) -> dict:
    """Counts used by the report and the manifest."""
    diseases, cases = built["diseases"], built["cases"]
    sizes = Counter(len(d["symptoms"]) for d in snapshot["diseases"])
    natural = [e for c in cases if c["wording"] == "natural" for e in c["present"] + c["absent"]]
    return {
        "diseases_with_symptoms": len(snapshot["diseases"]),
        "diseases_below_min_match": sum(n for size, n in sizes.items() if size < min_match),
        "target_diseases": len(diseases),
        "diseases_by_split": dict(Counter(d["split"] for d in diseases)),
        "diseases_without_competitor": sum(d["competitor"] is None for d in diseases),
        "cases": len(cases),
        "cases_by_split": dict(Counter(c["split"] for c in cases)),
        "cases_by_scenario": dict(Counter(f"{c['wording']}/{c['completeness']}/{c['absent_variant']}" for c in cases)),
        "natural_expressions": {
            "total": len(natural),
            "from_synonym_or_paraphrase": sum(e["wording"] == "natural" for e in natural),
            "fallback_to_label": sum(e["wording"] == "exact" for e in natural),
        },
    }


# ---------------------------------------------------------------------------
# Saving and loading


def save_cases(dataset_dir: str | Path, built: dict, *, parameters: dict, sources: dict, statistics: dict,
               overwrite: bool = False) -> Path:
    """Write the cases and their manifest; refuse to replace them unless asked. Returns the manifest path.

    The cases file is not stored in git. When only the manifest exists, the cases
    are written again and must match its fingerprint; the manifest is kept.
    """
    dataset_dir = Path(dataset_dir)
    cases_path, manifest_path = dataset_dir / CASES_FILE, dataset_dir / MANIFEST_FILE
    if not overwrite and cases_path.exists():
        raise FileExistsError("UQM cases already exist. Archive them or pass overwrite=True.")
    if not overwrite and manifest_path.exists():
        _restore_cases(cases_path, built, read_json(manifest_path)["files"][CASES_FILE])
        return manifest_path
    write_json(cases_path, built)
    write_json(manifest_path, {
        "schema_version": "1.0", "dataset_version": DATASET_ID,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "retrospective_exploratory",
        "files": {CASES_FILE: sha256_bytes(cases_path.read_bytes())},
        "parameters": parameters, "sources": sources, "statistics": statistics,
    })
    return manifest_path


def _restore_cases(path: Path, built: dict, expected_sha256: str) -> None:
    """Write rebuilt cases so that they match the recorded fingerprint, whichever line endings it was made with."""
    write_json(path, built)
    unix = path.read_bytes().replace(b"\r\n", b"\n")
    for data in (unix, unix.replace(b"\n", b"\r\n")):
        if sha256_bytes(data) == expected_sha256:
            path.write_bytes(data)
            return
    path.unlink()
    raise ValueError("The rebuilt cases differ from the ones described by the manifest.")


def load_cases(dataset_dir: str | Path) -> tuple[dict, dict]:
    """Load the cases and manifest, verifying the recorded file fingerprint."""
    dataset_dir = Path(dataset_dir)
    manifest = read_json(dataset_dir / MANIFEST_FILE)
    for name, digest in manifest["files"].items():
        if sha256_bytes((dataset_dir / name).read_bytes()) != digest:
            raise ValueError(f"{name} does not match its manifest fingerprint.")
    return read_json(dataset_dir / CASES_FILE), manifest


def check_mapping_run(run: dict, *, mapping_dataset_sha256: str, built: dict) -> dict:
    """Confirm that a mapping benchmark run covers every expression used by the cases."""
    if run["test_file_sha256"] != mapping_dataset_sha256:
        raise ValueError("The mapping run was made on a different version of the mapping dataset.")
    used = {e["mapping_case"] for c in built["cases"] for e in c["present"] + c["absent"]}
    missing = sorted(used - set(run["matches"]))
    if missing:
        raise ValueError(f"The mapping run has no result for {len(missing)} expressions, e.g. {missing[:3]}.")
    return {"config_name": run["config_name"], "run_id": run["run_id"], "model": run["model"],
            "expressions_used": len(used), "ontology_count": run["ontology_count"]}
