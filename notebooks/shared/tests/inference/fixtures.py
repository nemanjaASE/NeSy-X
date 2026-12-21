"""Shared fixtures for the disease inference tests: a small snapshot and a fake Neo4j session."""

from shared.inference import graph, scoring

# Diseases d1 and d2 share an identical profile, so they always tie.
SNAPSHOT = {
    "schema_version": "1.0", "snapshot_id": "disease-symptom-profiles-v1", "source": {},
    "graph_disease_count": 10, "has_symptom_edge_count": 11,
    "symptoms": [{"uri": f"s{i}", "label": f"S{i}", "weight": w}
                 for i, w in enumerate([1.0, 2.0, 3.0, 0.5, None])],
    "diseases": [
        {"uri": "d1", "label": "D1", "symptoms": ["s0", "s1"]},
        {"uri": "d2", "label": "D2", "symptoms": ["s0", "s1"]},
        {"uri": "d3", "label": "D3", "symptoms": ["s0", "s1", "s2", "s3"]},
        {"uri": "d4", "label": "D4", "symptoms": ["s2", "s3", "s4"]},
    ],
}


def profiles():
    """Return disease profiles, symptom weights and symptom labels keyed by URI."""
    prof = {d["uri"]: {"label": d["label"], "symptoms": list(d["symptoms"])} for d in SNAPSHOT["diseases"]}
    weights = {s["uri"]: s["weight"] for s in SNAPSHOT["symptoms"]}
    labels = {s["uri"]: s["label"] for s in SNAPSHOT["symptoms"]}
    return prof, weights, labels


class FakeRecord:
    def __init__(self, values):
        self.values = values

    def data(self):
        return dict(self.values)


class CypherLikeSession:
    """Answer the pipeline queries with records computed from the snapshot.

    ``unlinked`` lists extra Symptom URIs that exist in the graph but belong to no disease.
    """

    def __init__(self, shift=0.0, unlinked=()):
        self.shift = shift
        self.unlinked = set(unlinked)

    def run(self, query, **params):
        prof, weights, labels = profiles()
        if query == graph.SYMPTOM_WEIGHTS_QUERY:
            return [FakeRecord({"uri": u, "label": labels[u], "weight": weights[u]})
                    for u in params["uris"] if u in labels]
        if query == graph.SYMPTOM_LINKS_QUERY:
            known = set(labels) | self.unlinked
            return [FakeRecord({"uri": u, "diseases": sum(u in p["symptoms"] for p in prof.values())})
                    for u in params["uris"] if u in known]
        uri = {label: u for u, label in labels.items()}
        rows = scoring.score_profiles(prof, weights, [uri[s] for s in params["present_symptoms"]],
                                        [uri[s] for s in params["absent_symptoms"]],
                                        min_match=params["min_match"])
        out = []
        for row in rows:
            row = dict(row, normalized_score=row["normalized_score"] + self.shift)
            for key in ("matched_symptoms", "missing_symptoms", "blocking_symptoms"):
                row[key] = [labels[s] for s in row[key]]
            out.append(FakeRecord(row))
        return out
