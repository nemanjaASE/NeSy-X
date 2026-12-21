"""Tests of pipeline notebook 03: scoring rules, graph queries and the exported inference result."""

import contextlib
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from shared.inference import graph, scoring
from shared.paths import NOTEBOOKS_DIR
from shared.tests.inference.fixtures import CypherLikeSession, profiles


class ScoringTests(unittest.TestCase):
    def test_rules_match_the_query_definition(self):
        prof, weights, _ = profiles()
        rows = {r["uri"]: r for r in scoring.score_profiles(prof, weights, ["s0", "s1", "s2"], ["s3"], min_match=2)}
        self.assertEqual(set(rows), {"d1", "d2", "d3"})  # d4 matches only s2
        self.assertAlmostEqual(rows["d1"]["normalized_score"], 3.0 / 2 ** 0.5)
        self.assertAlmostEqual(rows["d3"]["normalized_score"], 6.0 / 2)
        self.assertFalse(rows["d3"]["passed_filter"])
        self.assertEqual(rows["d3"]["blocking_symptoms"], ["s3"])
        self.assertEqual(rows["d3"]["missing_symptoms"], ["s3"])

    def test_missing_weight_counts_as_zero(self):
        prof, weights, _ = profiles()
        rows = scoring.score_profiles(prof, weights, ["s2", "s4"], [], min_match=2)
        self.assertAlmostEqual(rows[0]["total_score"], 3.0)

    def test_symptom_disease_counts(self):
        session = CypherLikeSession(unlinked=["s9"])
        self.assertEqual(graph.symptom_disease_counts(session, ["s0", "s2", "s4", "s9", "s0"]),
                         {"s0": 3, "s2": 2, "s4": 1, "s9": 0})
        self.assertEqual(graph.symptom_disease_counts(session, []), {})
        with self.assertRaises(ValueError):
            graph.symptom_disease_counts(session, ["s0", "not-in-graph"])

    def test_symptom_weights_are_keyed_by_label(self):
        session = CypherLikeSession()
        self.assertEqual(graph.symptom_weights(session, ["s4", "s2", "s2"]), {"S2": 3.0, "S4": None})
        with self.assertRaises(ValueError):
            graph.symptom_weights(session, ["not-in-graph"])

    def test_ties_receive_rank_intervals(self):
        prof, weights, _ = profiles()
        ranked = scoring.annotate_ranks(scoring.score_profiles(prof, weights, ["s0", "s1"], [], min_match=2))
        top = [r for r in ranked if r["uri"] in {"d1", "d2"}]
        self.assertEqual({(r["rank_best"], r["rank_worst"], r["tie_size"]) for r in top}, {(1, 2, 2)})
        self.assertEqual(next(r for r in ranked if r["uri"] == "d3")["rank_best"], 3)
        with self.assertRaises(ValueError):
            scoring.annotate_ranks(list(reversed(ranked)))


class PipelineNotebookTests(unittest.TestCase):
    def execute(self, *, tamper=False, without_concepts=False):
        notebooks = NOTEBOOKS_DIR
        notebook = json.loads((notebooks / "pipeline/execution/03-inference-and-scoring.ipynb").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as destination:
            mapping_dir, output_dir = Path(destination) / "mapping", Path(destination) / "inference"
            mapping_dir.mkdir()
            trace = b'{"trace": true}'
            (mapping_dir / "mapping_trace.json").write_bytes(trace)
            matched = {
                "case_id": "case-1",
                "mapping_sha256": hashlib.sha256(b"other" if tamper else trace).hexdigest(),
                "present_symptoms": ["S0", "S1", "S2"], "absent_symptoms": ["S3"],
                "present_concepts": [{"uri": f"s{i}", "label": f"S{i}"} for i in range(3)],
                "absent_concepts": [{"uri": "s3", "label": "S3"}],
            }
            if without_concepts:
                del matched["present_concepts"], matched["absent_concepts"]
            (mapping_dir / "matched_symptoms.json").write_text(json.dumps(matched), encoding="utf-8")
            driver = types.SimpleNamespace(session=lambda: contextlib.nullcontext(CypherLikeSession()),
                                           close=lambda: None)
            adapters = {
                "neo4j": types.SimpleNamespace(GraphDatabase=types.SimpleNamespace(driver=lambda *a, **k: driver)),
                "dotenv": types.SimpleNamespace(load_dotenv=lambda *a, **k: False),
            }
            namespace = {}
            with (patch.dict(sys.modules, adapters),
                  patch.dict(os.environ, {"NEO4J_URL": "mock://", "NEO4J_USERNAME": "u", "NEO4J_PASSWORD": "p"}),
                  patch("pathlib.Path.cwd", return_value=notebooks),
                  contextlib.redirect_stdout(io.StringIO())):
                for cell in notebook["cells"]:
                    if cell["cell_type"] != "code":
                        continue
                    exec(compile("".join(cell["source"]), f"notebook:{cell['id']}", "exec"), namespace)
                    if re.search(r"^INFERENCE_DIR = ", "".join(cell["source"]), re.M):
                        namespace["MAPPING_DIR"], namespace["INFERENCE_DIR"] = mapping_dir, output_dir
            return json.loads((output_dir / "inference_result.json").read_text(encoding="utf-8"))

    def test_export_contains_ties_exclusions_and_links(self):
        result = self.execute()
        self.assertTrue(result["mapping"]["trace_verified"])
        self.assertEqual(result["counts"], {"included": 2, "excluded": 1, "top_tie_size": 2})
        self.assertEqual({d["uri"] for d in result["included"]}, {"d1", "d2"})
        self.assertEqual(result["excluded"][0]["blocking_symptoms"], ["S3"])
        self.assertEqual(result["inference"]["query_sha256"], graph.query_sha256())
        self.assertEqual(result["knowledge"]["symptom_disease_counts"], {"s0": 3, "s1": 3, "s2": 2, "s3": 2})
        self.assertEqual(result["knowledge"]["symptom_weights"], {"S0": 1.0, "S1": 2.0, "S2": 3.0, "S3": 0.5})

    def test_mismatched_mapping_trace_stops_the_notebook(self):
        with self.assertRaises(ValueError):
            self.execute(tamper=True)

    def test_mapping_without_concept_uris_stops_the_notebook(self):
        with self.assertRaisesRegex(ValueError, "concept URIs"):
            self.execute(without_concepts=True)


if __name__ == "__main__":
    unittest.main()
