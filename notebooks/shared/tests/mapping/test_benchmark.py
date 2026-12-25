"""Offline regression checks for candidate evidence and selective evaluation.

The controlled encoder is a software fixture, not a biomedical model. These
tests check decisions, accounting, leakage prevention and export contracts.
"""

import contextlib
from copy import deepcopy
import io
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from shared.mapping import benchmark as bench
from shared.mapping.benchmark import candidates, selective
from shared.mapping.benchmark.exports import llm_outcomes, metric_table
from shared.mapping.benchmark.metrics import score_predictions
from shared.mapping.benchmark.models import predict_cases
from shared.mapping.benchmark.thresholds import select_threshold
from shared.paths import NOTEBOOKS_DIR


ROOT = NOTEBOOKS_DIR


def case(i, group="SYNONYM", uri="urn:a", *, pending=False):
    """Build one reference with a unique input expression."""
    return {"id": f"{group}_{i:03d}", "group": group, "input_text": f"expression {group} {i}",
            "expected_action": None if pending else "reject" if group == "NO_MATCH" else "map",
            "expected_uri": None if pending or group == "NO_MATCH" else uri,
            "expected_label": None if pending or group == "NO_MATCH" else uri,
            "annotation_status": "pending_review" if pending else "reviewed"}


def prediction(reference, score=0.9, uri="urn:a", *, rich=False, threshold=0.9, count=3):
    """Construct controlled predictions; rich records obey the mapping contract."""
    item = {"input_symptom": reference["input_text"], "mapped_uri": uri,
            "mapped_symptom": uri, "similarity": score, "is_match": score >= threshold}
    if rich:
        uris = [uri] + [u for u in ("urn:a", "urn:b", "urn:c", "urn:d", "urn:e") if u != uri]
        retained = [{"rank": i + 1, "uri": u, "label": u, "similarity": score - i * .1}
                    for i, u in enumerate(uris[:count])]
        item.update(candidates=retained, mapping_margin=score - retained[1]["similarity"] if count > 1 else None,
                    applied_threshold=threshold, decision="accepted" if item["is_match"] else "abstained",
                    decision_reason="top1_at_or_above_threshold" if item["is_match"] else "top1_below_threshold")
    return item


def development_fixture():
    """Three mapping groups each contain one high-score hit and one lower error."""
    cases, predictions = [], []
    for group in ("SYNONYM", "PARAPHRASE", "TYPO"):
        for i, score, uri in ((1, .9, "urn:a"), (2, .7, "urn:b")):
            c = case(i, group)
            cases.append(c)
            predictions.append(prediction(c, score, uri))
    for i, score in ((1, .6), (2, .4)):
        c = case(i, "NO_MATCH")
        cases.append(c)
        predictions.append(prediction(c, score))
    return cases, predictions


def write_fixture(directory, extra=()):
    """Write two independent concept components with all mapping groups each."""
    ontology = [{"uri": f"urn:{name}", "label": name} for name in ("a", "b", "c")]
    cases = []
    for group in ("SYNONYM", "PARAPHRASE", "TYPO"):
        for i, name in enumerate(("a", "b"), 1):
            c = case(i, group, f"urn:{name}")
            c["input_text"] = f"{name} {group}"
            c["expected_label"] = name
            cases.append(c)
    for i in (1, 2):
        c = case(i, "NO_MATCH")
        c["input_text"] = f"unknown {i}"
        cases.append(c)
    c = case(1, "EXACT")
    c.update(input_text="a", expected_label="a")
    cases += [c, *extra]
    bench.write_json(directory / "datasets/symptom-full-test.json", cases)
    bench.write_json(directory / "datasets/ontology-symptoms.json", ontology)
    cases, ontology, identities = bench.load_inputs(directory)
    split = bench.grouped_split(cases, identities["test_file_sha256"], development_fraction=.5)
    bench.write_json(directory / "datasets/concept-split.json", split)
    config = {"name": "fixture", "model_name": "controlled/offline", "model_revision": "a" * 40,
              "input_prefix": "", "ontology_prefix": "", "normalize_embeddings": True,
              "threshold": .9, "batch_size": 4, "mapping_batch_size": 3, "max_seq_length": 32}
    bench.write_json(directory / "configs/fixture.json", config)
    return config, cases, ontology, identities, split


class FixtureEncoder:
    max_seq_length = 32
    device = "cpu"
    prompts = {}
    default_prompt_name = None

    def children(self):
        return []

    def get_sentence_embedding_dimension(self):
        return 3

    def encode(self, texts, **kwargs):
        vectors = {"a": [1, 0, 0], "b": [0, 1, 0], "c": [0, 0, 1], "unknown": [-1, -1, -1]}
        return np.asarray([vectors[text.split()[0]] for text in texts], dtype=float)


class ScalarPredictionTests(unittest.TestCase):
    def test_benchmark_scalar_call_still_accepts_records_without_kind(self):
        results = predict_cases(
            FixtureEncoder(),
            [{"uri": "urn:a", "label": "A"}, {"uri": "urn:b", "label": "B"}],
            np.eye(3)[:2], [{"input_text": "a"}, {"input_text": "unknown"}],
            {"mapping_batch_size": 1, "threshold": 0.9, "input_prefix": "",
             "normalize_embeddings": False, "batch_size": 2}, progress=None,
        )
        self.assertEqual([r["is_match"] for r in results], [True, False])
        self.assertTrue(all("kind" not in row for row in results))
        self.assertTrue(all(row["applied_threshold"] == 0.9 for row in results))


class CandidateTests(unittest.TestCase):
    def test_rescoring_keeps_rejected_alternatives_and_does_not_mutate_source(self):
        c = case(1)
        p = prediction(c, .93, rich=True)
        before = deepcopy(p)
        scored = score_predictions([c], [p], .95)["matches"][c["id"]][0]
        self.assertEqual(p, before)
        self.assertFalse(scored["is_match"])
        self.assertEqual(scored["applied_threshold"], .95)
        self.assertEqual(scored["outcome"], "AB")
        self.assertEqual(scored["candidates"], p["candidates"])
        candidates.validate_prediction(scored, require_candidates=True)

    def test_candidate_validation_rejects_corrupted_evidence(self):
        original = prediction(case(1), rich=True)
        edits = [lambda p: p["candidates"][1].update(uri="urn:a"),
                 lambda p: p["candidates"][1].update(rank=4),
                 lambda p: p.update(mapping_margin=.7),
                 lambda p: p.update(mapped_uri="urn:b"),
                 lambda p: p.update(applied_threshold=.95),
                 lambda p: p["candidates"][1].update(similarity=.99)]
        for edit in edits:
            corrupted = deepcopy(original)
            edit(corrupted)
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                candidates.validate_prediction(corrupted, require_candidates=True)
        with self.assertRaises(ValueError):
            candidates.validate_prediction(original, catalogue={"urn:a": "wrong label"})

    def test_top_k_recall_and_missing_evidence_are_distinct(self):
        cases = [case(1, uri="urn:b"), case(2, uri="urn:c"), case(3, uri="urn:e"),
                 case(4, "NO_MATCH"), case(5, pending=True)]
        predictions = [prediction(c, rich=True) for c in cases]
        rows = candidates.retrieval_metrics(cases, predictions, 5)["rows"]
        group = {r["k"]: r for r in rows if r["group"] == "SYNONYM"}
        self.assertEqual(group[1]["recall_at_k"], 0)
        self.assertEqual(group[3]["recall_at_k"], 2 / 3)
        self.assertEqual(group[3]["evaluated_cases"], 3)
        self.assertIsNone(group[5]["recall_at_k"])
        self.assertEqual(group[5]["missing_candidate_cases"], 3)

    def test_single_concept_caps_effective_k_and_has_no_margin(self):
        c = case(1)
        p = prediction(c, rich=True, count=1)
        candidates.validate_prediction(p)
        rows = candidates.retrieval_metrics([c], [p], 1)["rows"]
        self.assertTrue(all(r["effective_k"] == 1 for r in rows))
        self.assertEqual(next(r for r in rows if r["group"] == "SYNONYM" and r["k"] == 5)["recall_at_k"], 1)

    def test_outcomes_and_pending_denominators(self):
        cases = [case(i) for i in range(4)] + [case(4, pending=True)]
        predictions = [prediction(c, s, u) for c, s, u in zip(cases, [.95, .96, .8, .7, .99],
                                                           ["urn:a", "urn:b", "urn:a", "urn:b", "urn:b"])]
        result = score_predictions(cases, predictions, .9)
        summary = result["summary"]["SYNONYM"]
        self.assertEqual((summary["correct_accepted"], summary["wrong_accepted"], summary["abstained_evaluated"]), (1, 1, 2))
        self.assertEqual(summary["accepted_error_rate"], .5)
        self.assertIsNone(result["matches"][cases[-1]["id"]][0]["outcome"])


class SelectivePolicyTests(unittest.TestCase):
    def test_zero_cost_is_identical_to_legacy_including_ties(self):
        cases, predictions = development_fixture()
        rng = np.random.default_rng(41)
        for _ in range(25):
            for p in predictions:
                p["similarity"] = float(rng.choice([-.5, .4, .7, .9, 1.0]))
            legacy, _ = select_threshold(cases, predictions)
            result = selective.select_cost_sensitive_threshold(cases, predictions, cost=0)
            self.assertEqual(result["threshold"], legacy["threshold"])
            self.assertEqual(result["development_macro_utility"], legacy["macro_decision_accuracy"])

    def test_cost_two_expected_threshold_and_macro_utility(self):
        cases, predictions = development_fixture()
        selected = selective.select_cost_sensitive_threshold(cases, predictions, cost=2)
        self.assertEqual(selected["threshold"], np.nextafter(.7, np.inf))
        self.assertEqual(selected["development_macro_utility"], (.5 + .5 + .5 + 1) / 4)
        # Replicating TYPO leaves an equal-group objective unchanged.
        for i in range(20):
            c = case(10 + i, "TYPO")
            cases.append(c)
            predictions.append(prediction(c, .9 if i % 2 == 0 else .7, "urn:a" if i % 2 == 0 else "urn:b"))
        self.assertEqual(selective.select_cost_sensitive_threshold(cases, predictions, cost=2), selected)

    def test_constraints_require_per_group_precision_and_support(self):
        cases, predictions = development_fixture()
        curve = selective._development_grid(selective._validated_pairs(cases, predictions))
        feasible = selective._select_constrained(curve, precision_target=.95, max_false_acceptance=.05, min_accepted=1)
        self.assertEqual(feasible["status"], "selected")
        self.assertEqual(feasible["threshold"], np.nextafter(.7, np.inf))
        infeasible = selective._select_constrained(curve, precision_target=.95, max_false_acceptance=.05, min_accepted=2)
        self.assertEqual(infeasible["status"], "infeasible")
        self.assertIsNone(infeasible["threshold"])

    def test_reject_all_has_undefined_precision_and_correct_no_match_abstention(self):
        cases, predictions = development_fixture()
        row = selective._summaries(selective._validated_pairs(cases, predictions), [1])[0]
        self.assertIsNone(row["pooled"]["precision"])
        self.assertIsNone(row["pooled"]["risk"])
        self.assertEqual(row["groups"]["NO_MATCH"]["correct_rejections"], 2)
        self.assertEqual(row["groups"]["NO_MATCH"]["WA"], 0)

    def test_aurc_whole_ties_and_missing_margin(self):
        cases = [case(i) for i in range(3)]
        predictions = [prediction(c, s, uri) for c, s, uri in zip(cases, [.9, .8, .8], ["urn:a", "urn:b", "urn:a"])]
        report = selective.risk_coverage(cases, predictions)[0]
        self.assertAlmostEqual(report["aurc"], 2 / 9)
        self.assertIsNone(report["curve"][0]["risk"])
        self.assertEqual(len(report["curve"]), 3)
        reversed_report = selective.risk_coverage(cases[::-1], predictions[::-1])[0]
        self.assertEqual(report, reversed_report)
        missing = selective.risk_coverage(cases, predictions, signal="mapping_margin")[0]
        self.assertIsNone(missing["aurc"])
        self.assertEqual(missing["missing_signal_cases"], 3)

    def test_changing_test_predictions_cannot_change_selected_policies(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            config, cases, ontology, identities, split = write_fixture(directory)
            predictions = [prediction(c, .8, c["expected_uri"] or "urn:a") for c in cases]
            source = {**identities, "threshold": .9, "run_id": "fixture", "config_name": "fixture"}
            before = selective.analyze_threshold_policies(source, cases, predictions, split, min_accepted=1)
            for c, p in zip(cases, predictions):
                if split["assignments"][c["id"]] == "test":
                    p.update(similarity=.99, mapped_uri="urn:c", mapped_symptom="urn:c")
            after = selective.analyze_threshold_policies(source, cases, predictions, split, min_accepted=1)
            self.assertEqual(before["development_curve"], after["development_curve"])
            self.assertEqual([(p["name"], p["threshold"]) for p in before["policies"]],
                             [(p["name"], p["threshold"]) for p in after["policies"]])


def llm_cases():
    """Two expressions with a reference symptom and one without."""
    texts = {1: ("a wording", "urn:a"), 2: ("b wording", "urn:b"), 3: ("unknown wording", None)}
    return [{"id": f"LLM_{i:03d}", "group": "LLM", "input_text": text, "expected_uri": uri, "expected_label": uri,
             "expected_action": "map" if uri else "reject", "annotation_status": "reviewed"} for i, (text, uri) in texts.items()]


class LlmGroupTests(unittest.TestCase):
    def test_adding_the_group_moves_no_case_and_changes_no_selected_threshold(self):
        with tempfile.TemporaryDirectory() as folder:
            _, cases, _, _, split = write_fixture(Path(folder))
        extended = [*cases, *llm_cases()]
        bench.validate_cases(extended, {"urn:a", "urn:b", "urn:c"})
        after = bench.grouped_split(extended, "x", development_fraction=.5)
        self.assertEqual({k: v for k, v in after["assignments"].items() if not k.startswith("LLM")}, split["assignments"])
        self.assertEqual(after["counts"]["control"], {"EXACT": 1, "LLM": 3})
        for part in ("development", "test"):
            self.assertEqual(after["counts"][part], split["counts"][part])

    def test_outcomes_separate_wrong_mapping_from_a_missed_rejection(self):
        cases = llm_cases()
        predictions = [prediction(cases[0], .95, "urn:a"), prediction(cases[1], .95, "urn:a"), prediction(cases[2], .95, "urn:a")]
        summary = bench.score_predictions(cases, predictions, .9)["summary"]
        self.assertEqual(llm_outcomes(summary["LLM"]), {"with_symptom": 2, "correct": 1, "wrong": 1, "abstained": 0,
                                                        "without_symptom": 1, "correctly_rejected": 0})
        summary = bench.score_predictions(cases, predictions, .99)["summary"]
        self.assertEqual(llm_outcomes(summary["LLM"]), {"with_symptom": 2, "correct": 0, "wrong": 0, "abstained": 2,
                                                        "without_symptom": 1, "correctly_rejected": 1})
        self.assertIn("| LLM | 2 | 0 | 0 | 2 | 1 | 1 |", metric_table(summary))

    def test_datasets_without_the_group_keep_their_summary(self):
        cases, predictions = development_fixture()
        summary = bench.score_predictions(cases, predictions, .9)["summary"]
        self.assertNotIn("LLM", summary)
        self.assertNotIn("extraction model", metric_table(summary))


class ExportIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.config, self.cases, self.ontology, self.identities, self.split = write_fixture(self.directory)
        self.model = FixtureEncoder()
        self.vectors = bench.encode_catalogue(self.model, self.ontology, self.config)
        self.predictions = bench.predict_cases(self.model, self.ontology, self.vectors, self.cases, self.config, progress=None)

    def result(self):
        return bench.build_result(self.config, self.cases, self.ontology, self.identities,
                                  self.predictions, self.model, onto_vectors=self.vectors)

    def test_rich_json_round_trip_and_legacy_read_compatibility(self):
        result = self.result()
        path = bench.save_result(self.directory, result)
        restored = bench.read_json(path)
        loaded = bench.predictions_from_result(restored, self.cases, self.identities)
        self.assertEqual(loaded[0]["candidates"], self.predictions[0]["candidates"])
        rejected = next(p for p in loaded if p["expected_action"] == "reject")
        self.assertFalse(rejected["is_match"])
        self.assertEqual(len(rejected["candidates"]), 3)
        self.assertEqual(restored["ontology"]["concept_count"], 3)
        self.assertEqual(restored["schema_version"], "3.1")
        legacy = deepcopy(restored)
        legacy["schema_version"] = "3.0"
        for values in legacy["matches"].values():
            for key in ("candidates", "mapping_margin", "applied_threshold", "decision", "decision_reason"):
                values[0].pop(key)
        self.assertNotIn("candidates", bench.predictions_from_result(legacy, self.cases, self.identities)[0])
        runs, skipped = bench.discover_runs(self.directory)
        self.assertEqual(len(runs), 1)
        self.assertEqual(skipped, [])
        # The legacy API remains readable for historical comparisons.
        analysis = bench.analyze_threshold(restored, self.cases, loaded, self.split)
        self.assertIn("selected_threshold", analysis)
        comparison = bench.compare_runs(runs, self.cases, self.identities, self.split)
        self.assertEqual(len(comparison["fixed_threshold_test_partition"]), 4)

    def test_index_hash_tracks_vectors_and_loader_rejects_corrupt_trace(self):
        original = self.result()
        changed = bench.build_result(self.config, self.cases, self.ontology, self.identities,
                                     self.predictions, self.model, onto_vectors=self.vectors * 2)
        self.assertNotEqual(original["ontology"]["index_sha256"], changed["ontology"]["index_sha256"])
        self.assertEqual(original["ontology"]["catalogue_sha256"], changed["ontology"]["catalogue_sha256"])
        original["matches"][self.cases[0]["id"]][0]["mapping_margin"] = -1
        with self.assertRaises(ValueError):
            bench.predictions_from_result(original, self.cases, self.identities)

    def test_top_k_one_and_default_preserve_identical_decisions(self):
        one = bench.predict_cases(self.model, self.ontology, self.vectors, self.cases,
                                  {**self.config, "top_k": 1}, progress=None)
        for a, b in zip(one, self.predictions):
            self.assertEqual((a["mapped_uri"], a["similarity"], a["is_match"]), (b["mapped_uri"], b["similarity"], b["is_match"]))
            self.assertIsNone(a["mapping_margin"])
            self.assertNotIn("kind", a)

    def test_separate_notebooks_reuse_saved_predictions_in_a_fresh_namespace(self):
        import matplotlib
        matplotlib.use("Agg")
        import IPython.display

        old_cwd = Path.cwd()
        try:
            os.chdir(ROOT)
            with contextlib.redirect_stdout(io.StringIO()), patch.object(IPython.display, "display"):
                first = {"__name__": "__main__"}
                notebook = bench.read_json(ROOT / "benchmarks/semantic-mapping/01-mapping-benchmark.ipynb")
                with patch.object(bench, "create_model", return_value=self.model) as create:
                    for cell in notebook["cells"]:
                        if cell["cell_type"] != "code":
                            continue
                        code = "".join(cell["source"]).replace(
                            'BENCHMARK_DIR = paths.MAPPING_BENCHMARK_DIR',
                            f"BENCHMARK_DIR = Path({str(self.directory)!r})")
                        exec(compile(code, f"01:{cell['id']}", "exec"), first)
                        if re.search(r"^CONFIG_NAME = ", code, re.M):
                            first["CONFIG_NAME"] = "fixture"
                    create.assert_called_once()
                self.assertNotIn("threshold_analysis", first)
                self.assertNotIn("THRESHOLD_OPTIONS", first)
                source_path = first["result_path"]
                source_bytes = source_path.read_bytes()
                self.assertFalse(list((self.directory / "results").glob("**/threshold-policies.json")))

                # A fresh kernel has no model, vectors or variables from 01.
                second = {"__name__": "__main__"}
                notebook = bench.read_json(ROOT / "benchmarks/semantic-mapping/02-threshold-selection.ipynb")
                with patch.object(bench, "create_model", side_effect=AssertionError("02 must not load a model")), \
                     patch.object(bench, "predict_cases", side_effect=AssertionError("02 must not run inference")):
                    for cell in notebook["cells"]:
                        if cell["cell_type"] != "code":
                            continue
                        code = "".join(cell["source"]).replace(
                            'BENCHMARK_DIR = paths.MAPPING_BENCHMARK_DIR',
                            f"BENCHMARK_DIR = Path({str(self.directory)!r})")
                        exec(compile(code, f"02:{cell['id']}", "exec"), second)
                        if re.search(r"^CONFIG_NAME = ", code, re.M):
                            second["CONFIG_NAME"] = "fixture"
                self.assertNotIn("model", second)
                self.assertEqual(source_path.read_bytes(), source_bytes)

            exports = list((self.directory / "results").glob("**/threshold-policies.json"))
            self.assertEqual(len(exports), 1)
            saved = bench.read_json(exports[0])
            self.assertEqual(saved["evaluation_status"], "retrospective_exploratory")
            self.assertTrue((exports[0].parent / "risk-coverage.svg").is_file())
            html = (exports[0].parent / "results.html").read_text(encoding="utf-8")
            self.assertEqual(html.count('<article class="nesy-result">'), 1)
            self.assertEqual(html.count('src="data:image/png;base64,'), 2)
            self.assertEqual(html.count('<table>'), 14)
            self.assertIn("NeSy-X · Benchmark 02", html)
            for partition in ("Development", "Test"):
                self.assertIn(f"{partition} · AURC figure and exact values", html)
                for group in ("SYNONYM", "PARAPHRASE", "TYPO", "NO_MATCH"):
                    self.assertIn(f"{partition} · {group} · CA / WA / AB", html)
            self.assertEqual(len(saved["source_run_sha256"]), 64)
            diagnostic = bench.read_json(second["diagnostic_dir"] / "threshold-diagnostics.json")
            self.assertEqual(diagnostic["selected_policy_name"], "cost_sensitive_primary")
            self.assertTrue((second["diagnostic_dir"] / "results.html").is_file())
        finally:
            os.chdir(old_cwd)

    def test_saved_run_selection_is_portable_and_pinnable(self):
        first = self.result()
        first["created_at"] = "2026-01-01T00:00:00+00:00"
        first_path = bench.save_result(self.directory, first)
        second = self.result()
        second["created_at"] = "2026-01-02T00:00:00+00:00"
        second_path = bench.save_result(self.directory, second)
        self.assertEqual(bench.load_saved_run(self.directory, "fixture")[0], second_path)
        self.assertEqual(bench.load_saved_run(self.directory, "fixture", run_id=first["run_id"])[0], first_path)
        with self.assertRaises(FileNotFoundError):
            bench.load_saved_run(self.directory, "fixture", run_id="missing")
        for invalid in ("../escape", "a/b", "a\\b", "C:run", "", "."):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                bench.load_saved_run(self.directory, "fixture", run_id=invalid)
        second["run_id"] = "different-id"
        bench.write_json(second_path, second)
        with self.assertRaises(ValueError):
            bench.load_saved_run(self.directory, "fixture", run_id=second_path.parent.name)

    def test_diagnostics_use_primary_cost_instead_of_legacy_and_preserve_inputs(self):
        from shared.mapping.benchmark import diagnostics, threshold_report

        source = self.result()
        controlled = []
        for c in self.cases:
            score = {"SYNONYM": .92, "PARAPHRASE": .91, "TYPO": .99, "NO_MATCH": .1, "EXACT": 1.0}[c["group"]]
            uri = "urn:c" if c["group"] == "SYNONYM" else c["expected_uri"] or "urn:a"
            controlled.append(prediction(c, score, uri))
        analysis = selective.analyze_threshold_policies(source, self.cases, controlled, self.split)
        before = deepcopy((source, controlled, analysis))
        policy = next(p for p in analysis["policies"] if p["name"] == "cost_sensitive_primary")
        legacy = next(p for p in analysis["policies"] if p["name"] == "legacy")
        self.assertNotEqual(policy["threshold"], legacy["threshold"])
        report = diagnostics.build_diagnostics(source, self.cases, controlled, self.split, analysis)
        self.assertEqual(report["selected_threshold"], policy["threshold"])
        self.assertEqual(report["selection_criterion"], policy["criterion_id"])
        for row in report["fixed_policy_comparison"]:
            if row["policy"] == "development_selected" and row["group"] != "ALL_NON_EXACT":
                expected = policy["evaluation"][row["partition"]]["groups"][row["group"]]
                self.assertEqual((row["correct_accepted"], row["wrong_accepted"], row["rejected"]),
                                 (expected["CA"], expected["WA"], expected["AB"]))
        self.assertIn("Primary cost-sensitive (c=2)", threshold_report.development_table_html(report))
        self.assertEqual((source, controlled, analysis), before)
        with self.assertRaises(ValueError):
            diagnostics.build_diagnostics({**source, "run_id": "other"}, self.cases, controlled, self.split, analysis)
        zero = selective.analyze_threshold_policies(source, self.cases, controlled, self.split, primary_cost=0)
        self.assertEqual(diagnostics.build_diagnostics(source, self.cases, controlled, self.split, zero)["selected_policy_name"], "legacy")
        old = bench.analyze_threshold(source, self.cases, controlled, self.split)
        self.assertEqual(diagnostics.build_diagnostics(source, self.cases, controlled, self.split, old)["selected_threshold"], old["selected_threshold"])


if __name__ == "__main__":
    unittest.main()
