"""Offline regression checks for pipeline candidate traces and provenance."""

import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from shared.mapping.trace import (
    input_encoder_identity,
    manual_threshold_policy,
    ontology_identity,
)
from shared.mapping.matching import is_obsolete_label, map_findings, resolve_thresholds
from shared.paths import NOTEBOOKS_DIR


class ControlledEncoder:
    """Return known vectors, with no model downloads or inference dependencies."""

    max_seq_length = 512
    default_prompt_name = None
    prompts = {}

    def __init__(self, *args, vectors=None, **kwargs):
        self.vectors = vectors

    def children(self):
        return []

    def encode(self, texts, **kwargs):
        if self.vectors is not None:
            return np.asarray(self.vectors)
        vectors = {"alpha": [1, 0], "beta": [0, 1], "unknown": [-1, -1], "conflict": [1, 0]}
        vectors["borderline"] = [0.93, np.sqrt(1 - 0.93 ** 2)]
        return np.asarray([vectors[text] for text in texts], dtype=float)


class MappingTests(unittest.TestCase):
    def map(self, vectors=None, **overrides):
        options = {
            "model": ControlledEncoder(vectors=[[1, 0]] if vectors is None else vectors),
            "onto_uris": ["urn:a", "urn:b", "urn:c"],
            "onto_labels": ["A", "B", "C"],
            "onto_vectors": [[1, 0], [1, 0], [0, 1]],
            "threshold": 0.9,
        }
        options.update(overrides)
        return map_findings([{"input_symptom": "alpha", "kind": "present"}], **options)[0]

    def test_top1_and_exact_ties_keep_catalogue_order(self):
        result = self.map()
        self.assertEqual(result["mapped_uri"], "urn:a")
        self.assertEqual([c["uri"] for c in result["candidates"]], ["urn:a", "urn:b", "urn:c"])
        self.assertEqual([c["rank"] for c in result["candidates"]], [1, 2, 3])
        self.assertEqual(result["mapping_margin"], 0.0)
        self.assertTrue(result["is_match"])

    def test_threshold_is_inclusive_and_does_not_filter_candidates(self):
        result = self.map(vectors=[[0.6, 0.8]], threshold=0.8)
        self.assertEqual(result["mapped_uri"], "urn:c")
        self.assertTrue(result["is_match"])
        self.assertAlmostEqual(result["mapping_margin"], 0.2)
        rejected = self.map(vectors=[[0.6, 0.8]], threshold=np.nextafter(0.8, np.inf))
        self.assertFalse(rejected["is_match"])
        self.assertEqual(rejected["candidates"], result["candidates"])

    def test_one_retained_candidate_has_undefined_margin(self):
        self.assertIsNone(self.map(top_k=1)["mapping_margin"])
        one = self.map(onto_uris=["urn:a"], onto_labels=["A"], onto_vectors=[[1, 0]])
        self.assertEqual(len(one["candidates"]), 1)
        self.assertIsNone(one["mapping_margin"])

    def test_invalid_top_k_and_duplicate_uris_fail(self):
        for value in (0, -1, True, 2.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.map(top_k=value)
        with self.assertRaises(ValueError):
            self.map(onto_uris=["urn:a", "urn:a", "urn:c"])

    def test_empty_findings_do_not_need_an_encoder(self):
        self.assertEqual(map_findings([], model=None, onto_uris=[], onto_labels=[], onto_vectors=[], threshold=0.9), [])


class PolarityThresholdTests(unittest.TestCase):
    def map(self, findings, threshold):
        return map_findings(
            findings, model=ControlledEncoder(),
            onto_uris=["urn:a", "urn:b"], onto_labels=["A", "B"],
            onto_vectors=[[1, 0], [0, 1]], threshold=threshold,
        )

    def test_same_score_has_different_outcomes_at_polarity_cutoffs(self):
        thresholds = {"present": 0.90, "absent": 0.95}
        findings = [{"input_symptom": "borderline", "kind": kind} for kind in thresholds]
        present, absent = self.map(findings, thresholds)
        self.assertAlmostEqual(present["similarity"], 0.93)
        self.assertEqual(present["candidates"], absent["candidates"])
        self.assertTrue(present["is_match"])
        self.assertFalse(absent["is_match"])
        self.assertEqual(present["applied_threshold"], 0.90)
        self.assertEqual(absent["applied_threshold"], 0.95)
        self.assertEqual(present["decision"], "accepted")
        self.assertEqual(absent["decision"], "abstained")
        self.assertEqual(absent["decision_reason"], "top1_below_threshold")
        self.assertEqual(thresholds, {"present": 0.90, "absent": 0.95})
        self.assertNotIn("is_match", findings[0])

    def test_absent_threshold_is_inclusive_at_exact_boundary(self):
        # Control the exact score to isolate >= from floating-point encoding.
        with patch("shared.mapping.matching.cosine_similarity", return_value=np.array([[0.95, 0.2]])):
            result = self.map([{"input_symptom": "borderline", "kind": "absent"}],
                              {"present": 0.90, "absent": 0.95})[0]
        self.assertTrue(result["is_match"])
        self.assertEqual(result["similarity"], result["applied_threshold"])
        self.assertEqual(result["decision_reason"], "top1_at_or_above_threshold")

    def test_scalar_and_equal_polarity_cutoffs_produce_identical_records(self):
        findings = [{"input_symptom": text, "kind": kind}
                    for kind in ("present", "absent") for text in ("alpha", "borderline", "unknown")]
        self.assertEqual(self.map(findings, 0.90), self.map(findings, {"present": 0.90, "absent": 0.90}))

    def test_invalid_thresholds_fail_even_for_empty_input(self):
        invalid = [None, True, "0.9", float("nan"), float("inf"), -1.1, 1.1, {},
                   {"present": 0.9}, {"absent": 0.9},
                   {"present": 0.9, "absent": 0.95, "other": 0.9},
                   {"present": 0.9, "absent": float("nan")},
                   {"present": 0.9, "absent": True},
                   {"present": 0.9, "absent": "0.95"}]
        for threshold in invalid:
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                self.map([], threshold)
        self.assertEqual(resolve_thresholds({"present": -1, "absent": 1}), {"present": -1.0, "absent": 1.0})

    def test_polarity_mapping_requires_a_recognized_kind_before_encoding(self):
        for kind in (None, "unknown", "", ["absent"]):
            finding = {"input_symptom": "alpha"}
            if kind is not None:
                finding["kind"] = kind
            with self.subTest(kind=kind), patch.object(ControlledEncoder, "encode") as encode:
                with self.assertRaises(ValueError):
                    self.map([finding], {"present": 0.90, "absent": 0.95})
                encode.assert_not_called()


class IdentityTests(unittest.TestCase):
    def test_catalogue_and_index_hashes_have_distinct_meanings(self):
        original = ontology_identity(["urn:a", "urn:b"], ["A", "B"], [[1, 0], [0, 1]])
        reordered = ontology_identity(["urn:b", "urn:a"], ["B", "A"], [[0, 1], [1, 0]])
        changed_vector = ontology_identity(["urn:a", "urn:b"], ["A", "B"], [[2, 0], [0, 1]])
        changed_label = ontology_identity(["urn:a", "urn:b"], ["Alias A", "B"], [[1, 0], [0, 1]])
        for other in (reordered, changed_vector):
            self.assertEqual(original["catalogue_sha256"], other["catalogue_sha256"])
            self.assertNotEqual(original["index_sha256"], other["index_sha256"])
        self.assertNotEqual(original["catalogue_sha256"], changed_label["catalogue_sha256"])
        self.assertNotEqual(original["index_sha256"], changed_label["index_sha256"])

    def test_index_hash_normalizes_storage_dtype_and_memory_layout(self):
        values = np.array([[1, 0], [0, 1]], dtype=np.float32)
        first = ontology_identity(["urn:a", "urn:b"], ["A", "B"], values)
        other = ontology_identity(["urn:a", "urn:b"], ["A", "B"], np.asfortranarray(values.astype(">f8")))
        self.assertEqual(first, other)

    def test_policy_is_explicitly_manual_and_shared(self):
        policy = manual_threshold_policy(0.9)
        self.assertEqual(policy["thresholds"], {"present": 0.9, "absent": 0.9})
        self.assertEqual(policy["source"]["kind"], "manual_reference")
        self.assertIsNone(policy["source"]["selection_artifact_sha256"])
        for threshold in (True, float("nan"), float("inf"), 1.1, "0.9"):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                manual_threshold_policy(threshold)

    def test_encoder_metadata_does_not_invent_a_revision(self):
        result = input_encoder_identity(ControlledEncoder(), model_name="controlled", requested_revision=None)
        self.assertFalse(result["revision_pinned"])
        self.assertIsNone(result["backbone_commit"])
        self.assertEqual(result["catalogue_compatibility"], "not_verified")
        empty = input_encoder_identity(None, model_name="controlled", requested_revision=None)
        self.assertEqual(empty["status"], "not_loaded_empty_input")

    def test_policy_mode_follows_resolved_values_and_does_not_alias_input(self):
        thresholds = {"present": 0.90, "absent": 0.95}
        policy = manual_threshold_policy(thresholds)
        self.assertEqual(policy["polarity_mode"], "polarity_specific_thresholds")
        self.assertEqual(policy["source"]["kind"], "manual_reference")
        thresholds["absent"] = 0.90
        self.assertEqual(policy["thresholds"]["absent"], 0.95)
        self.assertEqual(manual_threshold_policy(thresholds), manual_threshold_policy(0.90))
        with self.assertRaises(ValueError):
            manual_threshold_policy({"present": 0.90})

    def test_encoder_prompt_policy_is_recorded_without_changing_it(self):
        encoder = ControlledEncoder()
        encoder.default_prompt_name = "query"
        encoder.prompts = {"query": "query: "}
        default = input_encoder_identity(encoder, model_name="controlled", requested_revision=None)
        explicit = input_encoder_identity(encoder, model_name="controlled", requested_revision=None, encoding={"prefix": ""})
        self.assertEqual(default["effective_prompt"], "query: ")
        self.assertEqual(explicit["effective_prompt"], "")
        self.assertEqual(encoder.default_prompt_name, "query")


class ObsoleteLabelTests(unittest.TestCase):
    def test_rule_matches_the_benchmark_manifest_prefix(self):
        self.assertTrue(is_obsolete_label("obsolete faint"))
        self.assertTrue(is_obsolete_label("  Obsolete Gas Production "))
        self.assertFalse(is_obsolete_label("faint"))
        self.assertFalse(is_obsolete_label("obsolete"))
        self.assertFalse(is_obsolete_label("non-obsolete finding"))


class NotebookExportTests(unittest.TestCase):
    def execute_notebook(self, case, threshold=0.90, leading_rows=()):
        notebooks = NOTEBOOKS_DIR
        notebook = json.loads((notebooks / "pipeline/execution/02-semantic-mapping.ipynb").read_text(encoding="utf-8"))
        rows = [
            *leading_rows,
            {"uri": "urn:a", "label": "A", "embedding": [1, 0]},
            {"uri": "urn:b", "label": "B", "embedding": [0, 1]},
            {"uri": "urn:c", "label": "C", "embedding": [1, 0]},
        ]

        class Session:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def run(self, query):
                return [types.SimpleNamespace(data=lambda row=row: dict(row)) for row in rows]

        driver = types.SimpleNamespace(session=Session, close=lambda: None)
        adapters = {
            "neo4j": types.SimpleNamespace(GraphDatabase=types.SimpleNamespace(driver=lambda *a, **kw: driver)),
            "dotenv": types.SimpleNamespace(load_dotenv=lambda *a, **kw: False),
            "sentence_transformers": types.SimpleNamespace(SentenceTransformer=ControlledEncoder),
        }
        namespace = {}
        extracted = {"case_id": "case-of-notebook-01", **case}
        with (
            tempfile.TemporaryDirectory() as destination,
            patch.dict(sys.modules, adapters),
            patch.dict(os.environ, {"NEO4J_URL": "mock://offline", "NEO4J_USERNAME": "test", "NEO4J_PASSWORD": "test"}),
            patch("pathlib.Path.cwd", return_value=notebooks),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            extraction_path = Path(destination) / "extracted_symptoms.json"
            extraction_path.write_text(json.dumps(extracted), encoding="utf-8")
            # Cells are found by content: nbstripout renumbers cell ids on commit.
            for cell in notebook["cells"]:
                if cell["cell_type"] != "code":
                    continue
                source = "".join(cell["source"])
                exec(compile(source, f"notebook:{cell['id']}", "exec"), namespace)
                if "RESULTS_DIR = paths.MAPPING_RESULTS_DIR" in source:
                    namespace["RESULTS_DIR"] = namespace["EXTRACTION_DIR"] = Path(destination)
                    namespace["decision_policy"] = manual_threshold_policy(threshold)
            trace_bytes = (Path(destination) / "mapping_trace.json").read_bytes()
            trace = json.loads(trace_bytes)
            inputs = json.loads((Path(destination) / "matched_symptoms.json").read_text(encoding="utf-8"))
            self.assertEqual(hashlib.sha256(trace_bytes).hexdigest(), inputs["mapping_sha256"])
            self.assertEqual((trace["case_id"], inputs["case_id"]), (extracted["case_id"],) * 2)
            self.assertEqual(trace["extraction"]["extraction_sha256"],
                             hashlib.sha256(extraction_path.read_bytes()).hexdigest())
            self.assertEqual(trace["schema_version"], "semantic-mapping-trace-v2")
            self.assertEqual(trace["ontology"]["concept_count"], 3)
            self.assertEqual(trace["decision_policy"]["source"]["kind"], "manual_reference")
            self.assertEqual(trace["retrieval"]["top_k_retained"], 3)
            for match in trace["matches"]:
                cutoff = trace["decision_policy"]["thresholds"][match["kind"]]
                self.assertEqual(match["applied_threshold"], cutoff)
                accepted = match["similarity"] >= cutoff
                self.assertEqual(match["is_match"], accepted)
                self.assertEqual(match["decision"], "accepted" if accepted else "abstained")
                self.assertEqual(match["decision_reason"],
                                 "top1_at_or_above_threshold" if accepted else "top1_below_threshold")
            return trace, inputs

    def test_notebook_exports_candidates_abstentions_and_legacy_labels(self):
        trace, inputs = self.execute_notebook({
            "present": ["alpha", "beta", "alpha", "unknown", "conflict"],
            "absent": ["conflict"],
        })
        self.assertEqual(trace["counts"], {"extracted_count": 5, "mapped_count": 4, "unmapped_count": 1})
        self.assertEqual(trace["conflicting_uris"], ["urn:a"])
        self.assertEqual(inputs["present_symptoms"], ["A", "B"])
        self.assertEqual(inputs["absent_symptoms"], ["A"])
        self.assertEqual(inputs["absent_concepts"], [{"uri": "urn:a", "label": "A"}])
        rejected = next(m for m in trace["matches"] if m["input_symptom"] == "unknown")
        self.assertEqual(rejected["decision"], "abstained")
        self.assertEqual(rejected["kind"], "present")
        self.assertEqual(len(rejected["candidates"]), 3)
        self.assertEqual(rejected["applied_threshold"], 0.9)
        self.assertEqual(trace["threshold"], 0.9)

    def test_notebook_uses_polarity_cutoffs_and_excludes_abstained_absent_input(self):
        trace, inputs = self.execute_notebook(
            {"present": ["borderline"], "absent": ["borderline"]},
            threshold={"present": 0.90, "absent": 0.95},
        )
        self.assertEqual([row["is_match"] for row in trace["matches"]], [True, False])
        self.assertEqual(trace["counts"], {"extracted_count": 2, "mapped_count": 1, "unmapped_count": 1})
        self.assertEqual(trace["conflicting_uris"], [])
        self.assertEqual(inputs["present_symptoms"], ["A"])
        self.assertEqual(inputs["absent_symptoms"], [])
        self.assertEqual(inputs["absent_concepts"], [])
        self.assertEqual(trace["decision_policy"]["polarity_mode"], "polarity_specific_thresholds")
        self.assertIsNone(trace["threshold"])

    def test_obsolete_concepts_are_excluded_and_recorded(self):
        # Placed first with the same vector as urn:a, an unfiltered obsolete
        # node would win the exact tie through catalogue order.
        obsolete = {"uri": "urn:0", "label": "obsolete A", "embedding": [1, 0]}
        trace, inputs = self.execute_notebook({"present": ["alpha"], "absent": []}, leading_rows=[obsolete])
        self.assertEqual(trace["matches"][0]["mapped_uri"], "urn:a")
        self.assertNotIn("urn:0", [c["uri"] for c in trace["matches"][0]["candidates"]])
        candidate_filter = trace["ontology"]["source"]["candidate_filter"]
        self.assertEqual(candidate_filter["rule"], "label.strip().casefold().startswith('obsolete ')")
        self.assertEqual(
            (candidate_filter["loaded_count"], candidate_filter["excluded_count"], candidate_filter["retained_count"]),
            (4, 1, 3),
        )
        self.assertEqual(
            candidate_filter["excluded_uris_sha256"],
            hashlib.sha256(b'["urn:0"]').hexdigest(),
        )
        self.assertEqual(inputs["present_symptoms"], ["A"])

    def test_empty_case_exports_an_empty_trace_without_loading_model(self):
        trace, inputs = self.execute_notebook({"present": [], "absent": []})
        self.assertEqual(trace["matches"], [])
        self.assertEqual(trace["input_encoder"]["status"], "not_loaded_empty_input")
        self.assertEqual(inputs["present_symptoms"], [])
        self.assertEqual(inputs["absent_symptoms"], [])


if __name__ == "__main__":
    unittest.main()
