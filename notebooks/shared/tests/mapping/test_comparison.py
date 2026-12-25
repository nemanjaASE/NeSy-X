"""Offline comparisons verify provenance, common cohorts and missing policies."""
from copy import deepcopy
import contextlib
import io
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from shared.mapping import benchmark as bench
from shared.mapping.benchmark import comparison_report, selective
from shared.paths import NOTEBOOKS_DIR
from shared.tests.mapping.test_benchmark import FixtureEncoder, llm_cases, write_fixture

ROOT = NOTEBOOKS_DIR


class ModelComparisonTests(unittest.TestCase):
    extra_cases = ()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.config, self.cases, self.ontology, self.identities, self.split = write_fixture(self.directory, self.extra_cases)
        self.model = FixtureEncoder()
        self.runs, self.analyses = [], {}
        self.add_run("first")
        self.add_run("second")

    def add_run(self, name, *, top_k=3):
        config = {**self.config, "name": name, "top_k": top_k}
        vectors = bench.encode_catalogue(self.model, self.ontology, config)
        predictions = bench.predict_cases(self.model, self.ontology, vectors, self.cases, config, progress=None)
        result = bench.build_result(config, self.cases, self.ontology, self.identities,
                                    predictions, self.model, onto_vectors=vectors)
        path = bench.save_result(self.directory, result)
        self.runs.append((path, result))
        analysis = selective.analyze_threshold_policies(result, self.cases, predictions, self.split, min_accepted=1)
        analysis.update(source_run_sha256=bench.sha256_bytes(path.read_bytes()), source_run_path=str(path))
        dest = path.parent / "threshold-policies/20260101T000000Z-fixture/threshold-policies.json"
        bench.write_json(dest, analysis)
        self.analyses[name] = dest

    def compare(self, **kwargs):
        return bench.compare_runs(self.runs, self.cases, self.identities, self.split, **kwargs)

    def test_new_export_is_used_without_reselecting_or_trusting_stored_summary(self):
        path = self.analyses["first"]
        a = bench.read_json(path)
        primary = next(p for p in a["policies"] if p["name"] == "cost_sensitive_primary")
        primary["evaluation"]["test"]["groups"]["SYNONYM"]["CA"] = 999
        bench.write_json(path, a)
        source_before = [p.read_bytes() for p, _ in self.runs]
        with patch.object(selective, "analyze_threshold_policies", side_effect=AssertionError("No selection")), \
             patch.object(bench, "create_model", side_effect=AssertionError("No inference")):
            comparison = self.compare()
        row = next(r for r in comparison[comparison_report.SELECTED] if r["configuration"] == "first" and r["group"] == "SYNONYM")
        self.assertEqual(row["threshold"], primary["threshold"])
        self.assertEqual(row["correct_accepted"], 1)
        self.assertEqual(comparison["selected_policy"]["label"], "Primary cost-sensitive (c=2)")
        self.assertEqual([p.read_bytes() for p, _ in self.runs], source_before)

    def test_corrupt_provenance_is_rejected(self):
        path = self.analyses["first"]
        original = bench.read_json(path)
        for key in ("source_run_sha256", "source_run_id", "config_name", "test_file_sha256", "ontology_file_sha256", "split_sha256"):
            changed = {**original, key: "invalid"}
            bench.write_json(path, changed)
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.compare()
        bench.write_json(path, original)

    def test_cost_and_constraint_mismatches_are_rejected(self):
        path = self.analyses["second"]
        original = bench.read_json(path)
        for field, value in (("primary_cost", 4), ("precision_target", .90), ("min_accepted_per_mapping_group", 5)):
            changed = deepcopy(original)
            changed["parameters"][field] = value
            bench.write_json(path, changed)
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.compare()
        bench.write_json(path, original)

    def test_latest_export_and_explicit_analysis_id_are_distinct(self):
        original = bench.read_json(self.analyses["second"])
        changed = deepcopy(original)
        changed["parameters"]["primary_cost"] = 4
        latest = self.analyses["second"].parents[1] / "20260102T000000Z-fixture/threshold-policies.json"
        bench.write_json(latest, changed)
        with self.assertRaises(ValueError):
            self.compare()
        pinned = self.compare(analysis_ids={"second": "20260101T000000Z-fixture"})
        self.assertEqual(pinned["configurations"][1]["threshold_analysis"], str(self.analyses["second"].resolve()))
        with self.assertRaises(FileNotFoundError):
            self.compare(analysis_ids={"second": "missing"})
        with self.assertRaises(ValueError):
            self.compare(analysis_ids={"second": "../outside"})

    def test_missing_export_does_not_fall_back_to_legacy(self):
        self.analyses["first"].unlink()
        path = self.runs[0][0].parent / "threshold-selection/legacy/threshold-selection.json"
        bench.write_json(path, {"selected_threshold": .9})
        comparison = self.compare()
        self.assertEqual(comparison["configurations_missing_threshold_analysis"], ["first"])
        self.assertEqual(comparison["configurations"][0]["policy_status"], "missing_analysis")
        self.assertTrue(all(r["configuration"] == "second" for r in comparison[comparison_report.SELECTED]))
        self.assertEqual(len(comparison[comparison_report.FIXED]), 8)

    def test_missing_policy_is_not_reported_as_infeasible(self):
        p = self.analyses["first"]
        a = bench.read_json(p)
        a["policies"] = [v for v in a["policies"] if v["name"] != "cost_sensitive_primary"]
        bench.write_json(p, a)
        comparison = self.compare()
        self.assertEqual(comparison["configurations_missing_policy"], ["first"])
        self.assertEqual(comparison["configurations_infeasible_policy"], [])

    def test_infeasible_policy_remains_without_threshold_and_without_fake_zero_scores(self):
        for path in self.analyses.values():
            a = bench.read_json(path)
            a["parameters"]["min_accepted_per_mapping_group"] = 20
            policy = next(p for p in a["policies"] if p["name"] == "empirical_constraints")
            policy.update(status="infeasible", threshold=None, min_accepted_per_mapping_group=20,
                          reason="Insufficient accepted development examples", evaluation=None)
            bench.write_json(path, a)
        comparison = self.compare(policy_name="empirical_constraints")
        self.assertEqual(comparison[comparison_report.SELECTED], [])
        self.assertEqual(comparison["configurations_infeasible_policy"], ["first", "second"])
        html = comparison_report.comparison_html(comparison)
        self.assertIn("Infeasible", html)
        self.assertIn("No selected threshold is available", html)
        self.assertNotIn("Run notebook 02 for these", html)

    def test_common_candidate_and_paired_aurc_denominators(self):
        comparison = self.compare()
        for group in ("SYNONYM", "PARAPHRASE", "TYPO", "ALL_NON_EXACT"):
            rows = [r for r in comparison["aurc_test_partition"] if r["group"] == group]
            self.assertEqual(len({r["case_ids_sha256"] for r in rows}), 1)
            self.assertTrue(all(r["eligible_cases"] > 0 for r in rows))
        self.add_run("top1-only", top_k=1)
        missing = self.compare()
        self.assertTrue(all(r["eligible_cases"] == 0 and r["aurc"] is None for r in missing["aurc_test_partition"]))
        for row in missing["retrieval_test_partition"]:
            if row["k"] > 1:
                self.assertIsNone(row["recall_at_k"])
                self.assertEqual(row["evaluated_cases"], 0)
            else:
                self.assertEqual(row["recall_at_k"], 1)

    def test_status_and_policy_identity_survive_exports(self):
        import matplotlib
        matplotlib.use("Agg")
        comparison = self.compare(policy_name="cost_sensitive_c_4")
        path = comparison_report.save_comparison(self.directory, comparison)
        self.assertIn("Cost-sensitive (c=4)", path.read_text(encoding="utf-8"))
        data = (path.parent / "comparison-metrics.csv").read_text(encoding="utf-8")
        self.assertIn("cost_sensitive_c_4", data)
        self.assertTrue((path.parent / "comparison-policy-status.csv").is_file())
        self.assertTrue((path.parent / "test-aurc-comparison.svg").is_file())

    def test_notebook_03_runs_in_a_fresh_namespace_without_model_or_threshold_search(self):
        import matplotlib
        matplotlib.use("Agg")
        import IPython.display
        notebook = bench.read_json(ROOT / "benchmarks/semantic-mapping/03-compare-models.ipynb")
        previous_dir = Path.cwd()
        namespace = {"__name__": "__main__"}
        try:
            os.chdir(ROOT)
            with patch.object(IPython.display, "display"), contextlib.redirect_stdout(io.StringIO()), \
                 patch.object(bench, "create_model", side_effect=AssertionError("No model loading")), \
                 patch.object(selective, "analyze_threshold_policies", side_effect=AssertionError("No threshold search")):
                for cell in notebook["cells"]:
                    if cell["cell_type"] != "code":
                        continue
                    code = "".join(cell["source"]).replace(
                        'BENCHMARK_DIR = paths.MAPPING_BENCHMARK_DIR',
                        f"BENCHMARK_DIR = Path({str(self.directory)!r})")
                    exec(compile(code, f"03:{cell['id']}", "exec"), namespace)
                    if re.search(r"^CONFIG_NAMES = ", code, re.M):
                        namespace["CONFIG_NAMES"] = ["first", "second"]
            self.assertTrue(namespace["comparison_path"].is_file())
            self.assertEqual(namespace["comparison"]["schema_version"], "2.0")
        finally:
            os.chdir(previous_dir)


class LlmGroupComparisonTests(ModelComparisonTests):
    """Every comparison check again, on a dataset that contains the LLM group."""

    extra_cases = llm_cases()

    def test_the_group_is_reported_at_both_thresholds_and_outside_the_test_partition(self):
        comparison = self.compare()
        rows = comparison["llm_expressions"]
        self.assertEqual([(r["configuration"], r["policy"]) for r in rows],
                         [("first", "fixed"), ("first", "selected"), ("second", "fixed"), ("second", "selected")])
        self.assertTrue(all((r["map_cases"], r["reject_cases"]) == (2, 1) for r in rows))
        self.assertFalse(any(i.startswith("LLM") for i in comparison["test_case_ids"]))
        for text in (comparison_report.comparison_html(comparison), comparison_report.comparison_markdown(comparison)):
            self.assertIn("Expressions written by the extraction model", text)

    def test_the_other_groups_get_the_same_numbers_as_without_it(self):
        plain = ModelComparisonTests()
        try:
            plain.setUp()
            before = plain.compare()
        finally:
            plain.doCleanups()
        after = self.compare()
        drop = lambda rows: [{k: v for k, v in r.items() if k != "run_id"} for r in rows]
        for key in ("fixed_threshold_test_partition", "development_selected_threshold_test_partition"):
            self.assertEqual(drop(before[key]), drop(after[key]))
        self.assertNotIn("llm_expressions", before)


if __name__ == "__main__":
    unittest.main()
