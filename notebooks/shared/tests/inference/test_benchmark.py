"""Tests of the disease inference benchmark: snapshot, scenarios, evaluation and reports."""

import contextlib
import json
import tempfile
import unittest
from pathlib import Path

from shared.inference import benchmark as ib
from shared.inference import scoring
from shared.inference.benchmark.evaluation import evaluate_ranking_case
from shared.tests.inference.fixtures import SNAPSHOT, CypherLikeSession, profiles

CONFIG = {"name": "test", "min_match": 2, "hit_ks": [1, 3], "record_top_n": 5,
          "exclusion_min_shared_symptoms": 1, "exclusion_max_cases_per_disease": 3}


class EvaluationTests(unittest.TestCase):
    def case(self, target, present, absent=()):
        prof, weights, _ = profiles()
        rows = scoring.score_profiles(prof, weights, present, absent, min_match=2)
        return evaluate_ranking_case(rows, {"id": "c", "target_uri": target, "target_label": target,
                                            "present": list(present)}, ks=[1, 3], top_n=5)

    def test_outcomes_and_hit_bounds(self):
        tied = self.case("d1", ["s0", "s1"])
        self.assertEqual(tied["outcome"], "indistinguishable_top")
        self.assertEqual(tied["hits"]["1"], {"optimistic": 1, "pessimistic": 0, "expected": 0.5})
        self.assertEqual(self.case("d3", ["s0", "s1", "s2", "s3"])["outcome"], "correct_unique")
        self.assertEqual(self.case("d1", ["s0", "s1", "s2", "s3"])["outcome"], "outranked")
        self.assertEqual(self.case("d4", ["s0", "s1"])["outcome"], "not_ranked")
        self.assertEqual(self.case("d1", ["s0"])["outcome"], "no_candidates")


class ScenarioTests(unittest.TestCase):
    def truth(self):
        return ib.snapshot_ground_truth(SNAPSHOT, min_match=2)

    def test_every_symptom_and_pair_is_removed_once_with_equal_disease_weight(self):
        scenarios = ib.ranking_cases(self.truth())
        d3_single = [c for c in scenarios["drop_1"] if c["target_uri"] == "d3"]
        self.assertEqual(sorted(c["dropped"][0] for c in d3_single), ["s0", "s1", "s2", "s3"])
        self.assertEqual({c["weight"] for c in d3_single}, {0.25})
        d3_pairs = [c for c in scenarios["drop_2"] if c["target_uri"] == "d3"]
        self.assertEqual(len(d3_pairs), 6)
        self.assertAlmostEqual(sum(c["weight"] for c in d3_pairs), 1.0)
        self.assertEqual({c["target_uri"] for c in scenarios["drop_2"]}, {"d3", "d4"})  # two-symptom lists skipped
        self.assertEqual(len(scenarios["full"]), 4)

    def test_summary_counts_every_disease_once(self):
        prof, weights, _ = profiles()
        summary = ib.evaluate_ranking(prof, weights, ib.ranking_cases(self.truth())["drop_1"], CONFIG)["summary"]
        self.assertEqual((summary["diseases"], summary["cases"]), (4, 2 + 2 + 4 + 3))
        self.assertAlmostEqual(sum(summary["outcome_rates"].values()), 1.0)
        self.assertAlmostEqual(sum(summary["outcomes"].values()), 4.0)

    def test_exclusion_succeeds_by_construction_and_is_deterministic(self):
        prof, weights, _ = profiles()
        cases = ib.exclusion_cases(self.truth())
        self.assertEqual(cases, ib.exclusion_cases(self.truth()))
        summary = ib.evaluate_exclusion(prof, weights, cases, CONFIG)["summary"]
        self.assertEqual((summary["exclusion_rate"], summary["survival_rate"]), (1.0, 1.0))


class ReportTests(unittest.TestCase):
    def test_reports_use_readable_names_and_render(self):
        from shared.inference.benchmark import report
        prof, weights, labels = profiles()
        truth = ScenarioTests().truth()
        scenarios = {n: ib.evaluate_ranking(prof, weights, c, CONFIG) for n, c in ib.ranking_cases(truth).items()}
        exclusion = ib.evaluate_exclusion(prof, weights, ib.exclusion_cases(truth), CONFIG)
        manifest = {"files": {"disease-profiles.json": "0" * 64}, "created_at": "2026-01-01T00:00:00",
                    "statistics": ib.profile_statistics(SNAPSHOT), "pipeline_query_sha256": "0" * 64,
                    "parity": {"cases": 2, "mismatched_cases": 0, "compared_fields": ["a"], "score_tolerance": 1e-9}}
        results = ib.build_results(CONFIG, manifest, scenarios, exclusion)
        html = (report.snapshot_html(manifest) + report.ranking_html(results)
                + report.topk_html(results) + report.exclusion_html(results))
        for readable in ("All symptoms reported", "Cannot decide", "No answer", "Yes, certainly", "Maybe",
                         "Top-1: is the correct disease the first suggestion?"):
            self.assertIn(readable, html)
        for internal in ("drop_1", "no_candidates", "indistinguishable_top"):
            self.assertNotIn(internal, html)
        self.assertIn("| All symptoms reported |", report.results_markdown(results))
        # The three Top-k answers must add up to 100% for every scenario and k.
        for scenario in results["scenarios"].values():
            for hit in scenario["summary"]["hits"].values():
                self.assertAlmostEqual(sum(report._answers(hit).values()), 1.0)


class SnapshotTests(unittest.TestCase):
    def cases(self):
        return [{"id": "a", "present": ["s0", "s1", "s2"], "absent": ["s3"]},
                {"id": "b", "present": ["s2", "s3", "s4"], "absent": []}]

    def test_parity_detects_score_differences(self):
        for shift, expected in ((0.0, 0), (0.01, 2)):
            open_session = lambda shift=shift: contextlib.nullcontext(CypherLikeSession(shift))
            parity = ib.check_parity(open_session, SNAPSHOT, self.cases(), min_match=2, workers=2, progress=None)
            self.assertEqual(parity["mismatched_cases"], expected)

    def test_validation_rejects_duplicate_labels(self):
        broken = json.loads(json.dumps(SNAPSHOT))
        broken["symptoms"][1]["label"] = "S0"
        with self.assertRaises(ValueError):
            ib.validate_snapshot(broken)

    def test_save_and_load_verify_fingerprints(self):
        parity = {"cases": 2, "mismatched_cases": 0}
        with tempfile.TemporaryDirectory() as directory:
            ib.save_snapshot(directory, SNAPSHOT, parity)
            with self.assertRaises(FileExistsError):
                ib.save_snapshot(directory, SNAPSHOT, parity)
            snapshot, manifest = ib.load_snapshot(directory)
            self.assertEqual(manifest["statistics"]["diseases_in_identical_profile_groups"], 2)
            (Path(directory) / "disease-profiles.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                ib.load_snapshot(directory)
        with self.assertRaises(ValueError):
            ib.save_snapshot(".", SNAPSHOT, {"cases": 1, "mismatched_cases": 1})


if __name__ == "__main__":
    unittest.main()
