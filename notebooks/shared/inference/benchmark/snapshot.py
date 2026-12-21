"""Export, validate and fingerprint the frozen disease–symptom snapshot.

Only the export and the parity check need Neo4j. Everything else in the disease
inference benchmark reads the saved snapshot, so results do not depend on the
current state of the graph.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path

from ...files import read_json, sha256_bytes, write_json
from ..graph import HAS_SYMPTOM, query_sha256, read, run_cypher
from ..scoring import TIE_TOLERANCE, score_profiles, scores_tied

SNAPSHOT_ID = "disease-symptom-profiles-v1"
SNAPSHOT_FILE = "disease-profiles.json"
MANIFEST_FILE = "dataset-manifest.json"

EXPORT_QUERIES = {
    "has_symptom_edges": (
        "MATCH (d:Disease)-[r:n4sch__SCO_RESTRICTION]->(s:Symptom) "
        "WHERE r.onPropertyURI = $has_symptom "
        "RETURN d.uri AS disease_uri, d.n4sch__label[0] AS disease_label, s.uri AS symptom_uri"
    ),
    "symptoms": "MATCH (s:Symptom) RETURN s.uri AS uri, s.n4sch__label[0] AS label, s.weight AS weight",
    "disease_count": "MATCH (d:Disease) RETURN count(d) AS n",
}


def export_snapshot(session) -> dict:
    """Read disease profiles, all Symptom nodes and IC weights from Neo4j.

    Diseases are included when they have at least one ``has_symptom`` edge.
    Every Symptom node is kept, including nodes without disease links (their
    weight is null), so later analyses can see evidence that cannot score.
    """
    edges = read(session, EXPORT_QUERIES["has_symptom_edges"], has_symptom=HAS_SYMPTOM)
    symptoms = read(session, EXPORT_QUERIES["symptoms"])
    disease_count = read(session, EXPORT_QUERIES["disease_count"])[0]["n"]
    diseases: dict[str, dict] = {}
    for edge in edges:
        entry = diseases.setdefault(edge["disease_uri"], {
            "uri": edge["disease_uri"], "label": edge["disease_label"], "symptoms": set()})
        entry["symptoms"].add(edge["symptom_uri"])
    snapshot = {
        "schema_version": "1.0",
        "snapshot_id": SNAPSHOT_ID,
        "source": {
            "backend": "neo4j",
            "has_symptom": HAS_SYMPTOM,
            "queries": EXPORT_QUERIES,
            "exported_at": datetime.now(timezone.utc).isoformat(),
        },
        "graph_disease_count": int(disease_count),
        "has_symptom_edge_count": len(edges),
        "symptoms": sorted(({"uri": s["uri"], "label": s["label"],
                             "weight": None if s["weight"] is None else float(s["weight"])}
                            for s in symptoms), key=lambda s: s["uri"]),
        "diseases": sorted(({**d, "symptoms": sorted(d["symptoms"])} for d in diseases.values()),
                           key=lambda d: d["uri"]),
    }
    validate_snapshot(snapshot)
    return snapshot


def validate_snapshot(snapshot: dict) -> None:
    """Check identifiers, labels, references and weights; raise ValueError on failure."""
    if snapshot.get("snapshot_id") != SNAPSHOT_ID:
        raise ValueError("Unsupported disease-profile snapshot.")
    symptoms, diseases = snapshot["symptoms"], snapshot["diseases"]
    for kind, rows in (("symptom", symptoms), ("disease", diseases)):
        uris = [r["uri"] for r in rows]
        if len(set(uris)) != len(uris):
            raise ValueError(f"Duplicate {kind} URIs in the snapshot.")
        labels = [r["label"] for r in rows]
        if any(not isinstance(label, str) or not label.strip() for label in labels):
            raise ValueError(f"Every {kind} needs a non-empty label.")
        if len(set(labels)) != len(labels):
            raise ValueError(f"Duplicate {kind} labels; label-based pipeline matching would be ambiguous.")
    known = {s["uri"] for s in symptoms}
    for disease in diseases:
        if not disease["symptoms"] or any(s not in known for s in disease["symptoms"]):
            raise ValueError(f"Disease {disease['uri']} has no symptoms or an unknown symptom.")
    for symptom in symptoms:
        weight = symptom["weight"]
        if weight is not None and (isinstance(weight, bool) or not math.isfinite(weight)):
            raise ValueError(f"Symptom {symptom['uri']} has an invalid weight.")


def profiles_from_snapshot(snapshot: dict) -> tuple[dict, dict, dict]:
    """Return disease profiles, symptom weights and symptom labels keyed by URI."""
    profiles = {d["uri"]: {"label": d["label"], "symptoms": list(d["symptoms"])} for d in snapshot["diseases"]}
    weights = {s["uri"]: s["weight"] for s in snapshot["symptoms"]}
    labels = {s["uri"]: s["label"] for s in snapshot["symptoms"]}
    return profiles, weights, labels


def profile_statistics(snapshot: dict) -> dict:
    """Describe profile sizes and diseases that share an identical symptom set."""
    sets = Counter(frozenset(d["symptoms"]) for d in snapshot["diseases"])
    sizes = Counter(len(d["symptoms"]) for d in snapshot["diseases"])
    return {
        "diseases_with_symptoms": len(snapshot["diseases"]),
        "symptom_nodes": len(snapshot["symptoms"]),
        "weighted_symptoms": sum(s["weight"] is not None for s in snapshot["symptoms"]),
        "has_symptom_edges": snapshot["has_symptom_edge_count"],
        "graph_disease_count": snapshot["graph_disease_count"],
        "identical_profile_groups": sum(1 for count in sets.values() if count > 1),
        "diseases_in_identical_profile_groups": sum(count for count in sets.values() if count > 1),
        "profile_size_distribution": {str(k): v for k, v in sorted(sizes.items())},
    }


def _compare_case(session, case: dict, profiles: dict, weights: dict, labels: dict, uri_by_label: dict,
                  min_match: int) -> list[str]:
    cypher = run_cypher(session, [labels[u] for u in case["present"]], [labels[u] for u in case["absent"]],
                        min_match=min_match)
    python = score_profiles(profiles, weights, case["present"], case["absent"], min_match=min_match)
    by_cypher = {r["uri"]: r for r in cypher}
    by_python = {r["uri"]: r for r in python}
    problems = []
    if set(by_cypher) != set(by_python):
        problems.append("different candidate diseases")
    for uri in set(by_cypher) & set(by_python):
        a, b = by_cypher[uri], by_python[uri]
        if (a["passed_filter"] != b["passed_filter"] or a["match_count"] != b["match_count"]
                or sorted(uri_by_label[s] for s in a["matched_symptoms"]) != b["matched_symptoms"]
                or sorted(uri_by_label[s] for s in a["blocking_symptoms"]) != b["blocking_symptoms"]
                or not scores_tied(a["normalized_score"], b["normalized_score"])):
            problems.append(f"different values for {uri}")
    return problems[:5]


def check_parity(open_session: Callable, snapshot: dict, cases: list[dict], *, min_match: int,
                 workers: int = 8, progress: Callable[[str], object] | None = print) -> dict:
    """Run every case through the Cypher query and the snapshot scorer and compare.

    ``open_session`` returns a new session context (for example ``driver.session``);
    cases are split over ``workers`` threads, each with its own session.
    Candidates must agree on the set of diseases, filter decision, match count,
    matched and blocking symptoms, and normalized score (up to ``TIE_TOLERANCE``).
    The order of equal scores is not compared because the query does not define it.
    """
    from concurrent.futures import ThreadPoolExecutor

    if type(workers) is not int or workers < 1:
        raise ValueError("workers must be a positive integer.")
    profiles, weights, labels = profiles_from_snapshot(snapshot)
    uri_by_label = {label: uri for uri, label in labels.items()}
    chunks = [cases[i::workers] for i in range(workers)]
    done = [0]

    def run(chunk):
        found = []
        with open_session() as session:
            for case in chunk:
                problems = _compare_case(session, case, profiles, weights, labels, uri_by_label, min_match)
                if problems:
                    found.append({"case_id": case["id"], "problems": problems})
                done[0] += 1
                if progress and done[0] % 500 == 0:
                    progress(f"Parity: compared {done[0]}/{len(cases)} cases.")
        return found

    with ThreadPoolExecutor(max_workers=workers) as pool:
        mismatches = sorted((m for found in pool.map(run, chunks) for m in found), key=lambda m: m["case_id"])
    return {"cases": len(cases), "mismatched_cases": len(mismatches), "examples": mismatches[:10],
            "compared_fields": ["disease set", "passed_filter", "match_count", "matched_symptoms",
                                "blocking_symptoms", "normalized_score"],
            "score_tolerance": TIE_TOLERANCE, "min_match": min_match}


def save_snapshot(dataset_dir: str | Path, snapshot: dict, parity: dict, *, overwrite: bool = False) -> Path:
    """Write the snapshot and its manifest; refuse to replace them unless asked.

    The manifest records the snapshot fingerprint, profile statistics, the
    pipeline query fingerprint and the parity result. Returns the manifest path.
    """
    if parity["mismatched_cases"]:
        raise ValueError("The snapshot scorer disagrees with the Cypher query; the snapshot is not saved.")
    dataset_dir = Path(dataset_dir)
    snapshot_path, manifest_path = dataset_dir / SNAPSHOT_FILE, dataset_dir / MANIFEST_FILE
    if not overwrite and (snapshot_path.exists() or manifest_path.exists()):
        raise FileExistsError("A snapshot already exists. Archive it or pass overwrite=True.")
    write_json(snapshot_path, snapshot)
    write_json(manifest_path, {
        "schema_version": "2.0",
        "dataset_version": SNAPSHOT_ID,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "frozen_snapshot",
        "files": {SNAPSHOT_FILE: sha256_bytes(snapshot_path.read_bytes())},
        "statistics": profile_statistics(snapshot),
        "pipeline_query_sha256": query_sha256(),
        "parity": parity,
    })
    return manifest_path


def load_snapshot(dataset_dir: str | Path) -> tuple[dict, dict]:
    """Load the snapshot and manifest, verifying the recorded file fingerprints."""
    dataset_dir = Path(dataset_dir)
    manifest = read_json(dataset_dir / MANIFEST_FILE)
    for name, digest in manifest["files"].items():
        if sha256_bytes((dataset_dir / name).read_bytes()) != digest:
            raise ValueError(f"{name} does not match its manifest fingerprint.")
    snapshot = read_json(dataset_dir / SNAPSHOT_FILE)
    validate_snapshot(snapshot)
    return snapshot, manifest
