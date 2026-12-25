"""Offline checks for building the UQM benchmark cases."""

import contextlib
import hashlib
import io
import json
import re
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

from shared.paths import NOTEBOOKS_DIR
from shared.uqm import benchmark as ub

# d1 and d2 have identical profiles; d5 has one symptom and cannot be ranked.
SNAPSHOT = {
    "symptoms": [{"uri": f"s{i}", "label": f"S{i}", "weight": w} for i, w in enumerate([1.0, 2.0, 3.0, 0.5, 4.0])],
    "diseases": [
        {"uri": "d1", "label": "D1", "symptoms": ["s0", "s1"]},
        {"uri": "d2", "label": "D2", "symptoms": ["s0", "s1"]},
        {"uri": "d3", "label": "D3", "symptoms": ["s0", "s1", "s2", "s3"]},
        {"uri": "d4", "label": "D4", "symptoms": ["s2", "s3", "s4"]},
        {"uri": "d5", "label": "D5", "symptoms": ["s4"]},
    ],
}


def mapping_cases():
    cases = []
    for i in range(5):
        cases.append({"id": f"EXACT_{i}", "group": "EXACT", "input_text": f"S{i}", "expected_action": "map",
                      "expected_uri": f"s{i}"})
        for j in range(2):
            cases.append({"id": f"TYPO_{i}{j}", "group": "TYPO", "input_text": f"S{i}~{j}",
                          "expected_action": "map", "expected_uri": f"s{i}"})
    cases.append({"id": "SYNONYM_0", "group": "SYNONYM", "input_text": "zero", "expected_action": "map",
                  "expected_uri": "s0"})
    cases.append({"id": "PARAPHRASE_2", "group": "PARAPHRASE", "input_text": "two-ish", "expected_action": "map",
                  "expected_uri": "s2"})
    cases.append({"id": "NO_MATCH_1", "group": "NO_MATCH", "input_text": "nothing", "expected_action": "reject",
                  "expected_uri": None})
    return cases


def build(seed=7):
    pool = ub.expression_pool(mapping_cases(), {c["id"]: "development" for c in mapping_cases()})
    return ub.build_cases(SNAPSHOT, pool, min_match=2, development_fraction=0.5, seed=seed)


class PoolAndSplitTests(unittest.TestCase):
    def test_expressions_are_grouped_by_reference_and_wording(self):
        pool = ub.expression_pool(mapping_cases(), {})
        self.assertEqual([e["mapping_case"] for e in pool["s0"]["natural"]], ["SYNONYM_0"])
        self.assertEqual(len(pool["s1"]["typo"]), 2)
        self.assertEqual(pool["s1"]["natural"], [])
        self.assertNotIn(None, pool)

    def test_split_keeps_identical_profiles_together_and_is_reproducible(self):
        targets = ub.eligible_diseases(SNAPSHOT, min_match=2)
        self.assertEqual([d["uri"] for d in targets], ["d1", "d2", "d3", "d4"])
        for seed in range(10):
            split = ub.split_diseases(targets, development_fraction=0.5, seed=seed)
            self.assertEqual(split["d1"], split["d2"])
            self.assertEqual(split, ub.split_diseases(targets, development_fraction=0.5, seed=seed))
        with self.assertRaises(ValueError):
            ub.split_diseases(targets, development_fraction=1.0, seed=1)

    def test_competitor_symptom_is_a_truthful_denial(self):
        profiles = {d["uri"]: {"label": d["label"], "symptoms": d["symptoms"]} for d in SNAPSHOT["diseases"]}
        weights = {s["uri"]: s["weight"] for s in SNAPSHOT["symptoms"]}
        labels = {s["uri"]: s["label"] for s in SNAPSHOT["symptoms"]}
        target = {"uri": "d1", "label": "D1", "symptoms": ["s0", "s1"]}
        competitor = ub.closest_competitor(target, profiles, weights, labels, min_match=2)
        # d2 has no symptom d1 lacks; d3 does, and s2 is its most informative such symptom.
        self.assertEqual((competitor["uri"], competitor["absent_symptom"]), ("d3", "s2"))
        self.assertNotIn(competitor["absent_symptom"], target["symptoms"])


class CaseTests(unittest.TestCase):
    def test_cases_cover_every_scenario_with_equal_disease_weight(self):
        built = build()
        cases = built["cases"]
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        self.assertEqual({c["target_uri"] for c in cases}, {"d1", "d2", "d3", "d4"})
        totals = defaultdict(float)
        for c in cases:
            totals[(c["target_uri"], c["wording"], c["completeness"], c["absent_variant"])] += c["weight"]
        self.assertTrue(all(abs(total - 1) < 1e-12 for total in totals.values()))
        for c in cases:
            if c["absent_variant"] == "competitor":
                profile = next(d["symptoms"] for d in SNAPSHOT["diseases"] if d["uri"] == c["target_uri"])
                self.assertNotIn(c["absent"][0]["uri"], profile)

    def test_wording_uses_the_right_expressions_and_falls_back_to_the_label(self):
        cases = build()["cases"]
        natural = next(c for c in cases if c["id"].startswith("natural-full-none") and c["target_uri"] == "d1")
        self.assertEqual([(e["mapping_case"], e["wording"]) for e in natural["present"]],
                         [("SYNONYM_0", "natural"), ("EXACT_1", "exact")])
        typo = next(c for c in cases if c["id"].startswith("typo-full-none") and c["target_uri"] == "d1")
        self.assertTrue(all(e["mapping_group"] == "TYPO" for e in typo["present"]))
        exact = next(c for c in cases if c["id"].startswith("exact-full-none") and c["target_uri"] == "d1")
        self.assertEqual([e["text"] for e in exact["present"]], ["S0", "S1"])

    def test_building_is_reproducible(self):
        self.assertEqual(build(seed=3), build(seed=3))
        self.assertNotEqual([e["mapping_case"] for c in build(seed=3)["cases"] for e in c["present"]],
                            [e["mapping_case"] for c in build(seed=4)["cases"] for e in c["present"]])

    def test_mapping_run_must_cover_every_expression(self):
        built = build()
        used = {e["mapping_case"] for c in built["cases"] for e in c["present"] + c["absent"]}
        run = {"test_file_sha256": "x", "config_name": "m", "run_id": "r", "model": "model", "ontology_count": 5,
               "matches": {case: [] for case in used}}
        self.assertEqual(ub.check_mapping_run(run, mapping_dataset_sha256="x", built=built)["expressions_used"],
                         len(used))
        with self.assertRaises(ValueError):
            ub.check_mapping_run(run, mapping_dataset_sha256="y", built=built)
        run["matches"].pop(sorted(used)[0])
        with self.assertRaises(ValueError):
            ub.check_mapping_run(run, mapping_dataset_sha256="x", built=built)

    def test_save_and_load_verify_the_fingerprint(self):
        built = build()
        with tempfile.TemporaryDirectory() as directory:
            ub.save_cases(directory, built, parameters={}, sources={}, statistics={})
            loaded, manifest = ub.load_cases(directory)
            self.assertEqual(loaded, built)
            with self.assertRaises(FileExistsError):
                ub.save_cases(directory, built, parameters={}, sources={}, statistics={})
            path = Path(directory) / "uqm-cases.json"
            path.write_text(path.read_text(encoding="utf-8") + " ", encoding="utf-8")
            with self.assertRaises(ValueError):
                ub.load_cases(directory)

    def test_mapping_split_must_match_the_dataset(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = json.dumps(mapping_cases()).encode("utf-8")
            (Path(directory) / "symptom-full-test.json").write_bytes(raw)
            (Path(directory) / "concept-split.json").write_text(json.dumps(
                {"dataset_sha256": hashlib.sha256(raw).hexdigest(), "assignments": {}}), encoding="utf-8")
            self.assertEqual(len(ub.load_mapping_dataset(directory)[0]), len(mapping_cases()))
            (Path(directory) / "concept-split.json").write_text(json.dumps(
                {"dataset_sha256": "0" * 64, "assignments": {}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                ub.load_mapping_dataset(directory)


def mapping_run():
    """Saved candidates for every synthetic expression, with known mapping outcomes."""
    other = {f"s{i}": f"s{(i + 1) % 5}" for i in range(5)}

    def record(best, similarity, second=None, second_similarity=0.8):
        second = second or other[best]
        return [{"candidates": [{"uri": best, "label": best.upper(), "similarity": similarity},
                                {"uri": second, "label": second.upper(), "similarity": second_similarity}]}]

    matches = {}
    for i in range(5):
        matches[f"EXACT_{i}"] = record(f"s{i}", 1.0)
        matches[f"TYPO_{i}0"] = record(f"s{i}", 0.95)   # accepted
        matches[f"TYPO_{i}1"] = record(f"s{i}", 0.85)   # not recognised
    matches["SYNONYM_0"] = record("s4", 0.93)            # read as another concept
    matches["PARAPHRASE_2"] = record("s2", 0.91)
    return {"matches": matches}


CONFIG = {"name": "test", "mapping_thresholds": {"present": 0.9, "absent": 0.95}, "min_match": 2}


def expression(key, uri):
    return {"mapping_case": key, "text": key, "uri": uri}


def case(target, present, absent=(), wording="exact"):
    return {"id": f"case-{target}-{len(present)}", "split": "development", "weight": 1.0, "wording": wording,
            "completeness": "full", "absent_variant": "competitor" if absent else "none", "target_uri": target,
            "present": [expression(k, u) for k, u in present], "absent": [expression(k, u) for k, u in absent]}


class EvaluationTests(unittest.TestCase):
    def evaluate(self, *args, **kwargs):
        from shared import uqm
        return ub.Evaluator(SNAPSHOT, mapping_run(), CONFIG, uqm.load_policy()).evaluate(case(*args, **kwargs))

    def test_clear_correct_answer_is_reliable(self):
        record = self.evaluate("d3", [(f"EXACT_{i}", f"s{i}") for i in range(4)])
        self.assertEqual((record["answer"], record["status"]), ("correct", "reliable"))
        self.assertEqual(record["mapping"], {"expressions": 4, "abstained": 0, "misread": 0})

    def test_identical_profiles_are_tied(self):
        record = self.evaluate("d1", [("EXACT_0", "s0"), ("EXACT_1", "s1")])
        self.assertEqual((record["answer"], record["status"], record["target_position"]),
                         ("tied", "cannot_distinguish", "1–2"))

    def test_misread_and_unrecognised_symptoms_are_counted(self):
        misread = self.evaluate("d1", [("SYNONYM_0", "s0"), ("EXACT_1", "s1")], wording="natural")
        self.assertEqual(misread["mapping"]["misread"], 1)
        self.assertEqual((misread["answer"], misread["status"]), ("no_answer", "insufficient_evidence"))
        typo = self.evaluate("d3", [("TYPO_01", "s0"), ("EXACT_1", "s1"), ("EXACT_2", "s2"), ("EXACT_3", "s3")],
                             wording="typo")
        self.assertEqual(typo["mapping"]["abstained"], 1)
        # Reading 'S0~1' as any of its candidates would not change the leader, so the reason is Low.
        self.assertEqual(typo["reasons"], [["unrecognised_symptom", "low"]])
        self.assertEqual((typo["answer"], typo["status"]), ("correct", "reliable"))

    def test_absent_threshold_applies_to_absent_expressions(self):
        # 0.93 is accepted for a present symptom but not for an absent one (threshold 0.95).
        record = self.evaluate("d3", [(f"EXACT_{i}", f"s{i}") for i in range(4)], absent=[("SYNONYM_0", "s4")])
        self.assertEqual(record["mapping"]["abstained"], 1)
        self.assertEqual(record["answer"], "correct")

    def test_summaries_use_case_weights(self):
        records = [
            {"weight": 1.0, "status": "reliable", "answer": "correct"},
            {"weight": 0.5, "status": "uncertain", "answer": "correct"},
            {"weight": 0.5, "status": "uncertain", "answer": "wrong"},
        ]
        summary = ub.separation(records)
        self.assertAlmostEqual(summary["reliable_share"], 0.5)
        self.assertAlmostEqual(summary["correct_when_not_reliable"], 0.5)
        self.assertAlmostEqual(summary["correct_kept_reliable"], 1 / 1.5)
        self.assertEqual(summary["not_correct_flagged"], 1.0)
        rows = {r["status"]: r for r in ub.status_summary(records)}
        self.assertAlmostEqual(rows["uncertain"]["wrong"], 0.5)
        self.assertEqual(rows["reliable"]["correct"], 1.0)
        self.assertIsNone(rows["cannot_distinguish"]["correct"])

    def test_contributions_cover_only_single_leading_diseases(self):
        def record(answer, status, reasons=(), leading=("d",)):
            return {"weight": 1.0, "answer": answer, "status": status, "leading": list(leading),
                    "reasons": [list(reason) for reason in reasons]}

        records = [
            record("correct", "reliable", [("unexplained_symptoms", "low")]),
            record("wrong", "uncertain", [("small_lead", "medium")]),
            record("wrong", "uncertain", [("uncertain_mapping", "medium"), ("little_evidence", "medium")]),
            record("wrong", "cannot_distinguish", leading=("d", "e")),
            record("tied", "cannot_distinguish", leading=("d", "e")),
            record("no_answer", "insufficient_evidence", leading=()),
        ]
        self.assertEqual(ub.single_leader(records), records[:3])
        rows = {(r["variant"], r["check"]): r for r in ub.contribution_summary(records)}
        accepted = {key: row["incorrect_reliable_cases"] for key, row in rows.items()}
        self.assertEqual((accepted["all", None], accepted["none", None], accepted["ranking_only", None]), (0, 2, 0))
        self.assertEqual((accepted["without", "lead"], accepted["without", "evidence_amount"]), (1, 0))
        self.assertEqual({row["cases"] for row in rows.values()}, {3})


class LimitTests(unittest.TestCase):
    CASES = [
        ("d3", [(f"EXACT_{i}", f"s{i}") for i in range(4)], ()),
        ("d3", [("PARAPHRASE_2", "s2"), ("EXACT_1", "s1"), ("EXACT_3", "s3")], ()),
        ("d3", [("TYPO_00", "s0"), ("EXACT_1", "s1"), ("EXACT_2", "s2")], [("EXACT_4", "s4")]),
        ("d3", [("TYPO_01", "s0"), ("EXACT_1", "s1"), ("EXACT_2", "s2"), ("EXACT_3", "s3")], ()),
    ]

    def test_profiles_reproduce_the_status_of_the_uqm(self):
        from shared import uqm
        policy, compared = uqm.load_policy(), set()
        for setting in [(0.005, 0.005, 0, 2), (0.02, 0.03, 0.2, 3), (0.06, 0.2, 0.9, 4)]:
            evaluator = ub.Evaluator(SNAPSHOT, mapping_run(), CONFIG,
                                     ub.with_limits(policy, dict(zip(ub.LIMITS, setting))))
            for arguments in self.CASES:
                record, profile = evaluator.evaluate(case(*arguments)), ub.case_profile(evaluator, case(*arguments))
                self.assertEqual(profile is None, len(record["leading"]) != 1)
                if profile:
                    self.assertEqual(ub.is_reliable(profile, setting), record["status"] == "reliable")
                    compared.add(record["status"])
        self.assertEqual(compared, {"reliable", "uncertain"})

    def test_requirement_applies_to_every_wording(self):
        def profile(wording, lead, correct, weight=1.0):
            return {"target_uri": "d", "wording": wording, "weight": weight, "correct": correct,
                    "always_blocked": False, "lead": lead, "matched": 5, "readings": []}

        # Without a lead threshold 'natural' is only 50% correct, although all cases together exceed 90%.
        profiles = [profile("exact", 0.05, True, 20.0), profile("typo", 0.5, True), profile("natural", 0.5, True),
                    profile("natural", 0.05, False)]
        grid = {"borderline_acceptance": [0.01], "ambiguous_mapping_margin": [0.01],
                "small_relative_lead": [0, 0.1], "few_matched_symptoms": [2]}
        profiles.append(profile("exact", 0.5, True))
        search = ub.LimitSearch(profiles, grid, {"d": 0})
        self.assertGreater(search.outcome((0.01, 0.01, 0, 2))["correct_when_reliable"], 0.9)
        self.assertEqual(search.select(0.9), (0.01, 0.01, 0.1, 2))
        self.assertEqual(search.select(0.5), (0.01, 0.01, 0, 2))
        self.assertEqual(search.select(0.5, fixed={"small_relative_lead": 0.1}), (0.01, 0.01, 0.1, 2))
        self.assertIsNone(ub.LimitSearch(profiles[:1], grid, {"d": 0}).select(0.5))

    def test_misread_denials_exclude_the_target(self):
        def record(uri, similarity, second):
            return [{"candidates": [{"uri": uri, "label": uri.upper(), "similarity": similarity},
                                    {"uri": second, "label": second.upper(), "similarity": similarity - 0.01}]}]

        run = mapping_run()
        run = {**run, "matches": {**run["matches"], "TYPO_40": record("s2", 0.96, "s4")}}
        cases = [c for c in build()["cases"] if c["target_uri"] in ("d3", "d4")]
        denials = ub.misread_denials(SNAPSHOT, mapping_cases(), run, cases, absent_threshold=0.95)
        mine = [c for c in denials if c["absent"][0]["mapping_case"] == "TYPO_40"]
        # d4 has s4, so denying it would not be truthful; only d3 qualifies.
        self.assertEqual([(c["target_uri"], c["denial"], c["dropped"]) for c in mine],
                         [("d3", "reported", []), ("d3", "unreported", ["s2"])])
        from shared import uqm
        evaluator = ub.Evaluator(SNAPSHOT, run, CONFIG, uqm.load_policy())
        reported, unreported = (evaluator.evaluate(c) for c in mine)
        self.assertEqual({reported["target_position"], unreported["target_position"]}, {"excluded"})
        self.assertEqual(reported["checks"]["polarity_conflicts"], "flagged")
        self.assertEqual(unreported["checks"]["polarity_conflicts"], "passed")
        self.assertEqual(unreported["checks"]["mapping_confidence"], "flagged")
        # Without s2 the excluded target would score below the leaders, so only the first case concerns C6.
        self.assertEqual((reported["checks"]["exclusions"], unreported["checks"]["exclusions"]), ("flagged", "passed"))

    def test_identical_diseases_share_a_fold(self):
        diseases = [{"uri": f"d{i}", "symptoms": [f"s{i // 2}", "x"]} for i in range(20)]
        folds = ub.disease_folds(diseases, folds=5, seed=1)
        self.assertEqual(set(folds.values()), set(range(5)))
        self.assertTrue(all(folds[f"d{i}"] == folds[f"d{i + 1}"] for i in range(0, 20, 2)))


class SaveTests(unittest.TestCase):
    def test_missing_cases_are_restored_only_when_they_match_the_manifest(self):
        built = {"diseases": [], "cases": [{"id": "a"}]}
        with tempfile.TemporaryDirectory() as folder:
            def save(content):
                return ub.save_cases(folder, content, parameters={}, sources={}, statistics={})

            manifest = save(built)
            cases, recorded = manifest.parent / "uqm-cases.json", manifest.read_bytes()
            with self.assertRaises(FileExistsError):
                save(built)
            cases.unlink()
            save(built)
            self.assertEqual(ub.load_cases(folder)[0], built)
            cases.unlink()
            with self.assertRaises(ValueError):
                save({"diseases": [], "cases": [{"id": "b"}]})
            self.assertFalse(cases.exists())
            self.assertEqual(manifest.read_bytes(), recorded)
            # A manifest made with the other line ending still identifies the same cases.
            document = json.loads(recorded)
            unix = (json.dumps(built, ensure_ascii=False, indent=2) + "\n").encode()
            for data in (unix, unix.replace(b"\n", b"\r\n")):
                document["files"]["uqm-cases.json"] = hashlib.sha256(data).hexdigest()
                manifest.write_text(json.dumps(document), encoding="utf-8")
                save(built)
                self.assertEqual(cases.read_bytes(), data)
                cases.unlink()


def saved_mapping_run():
    """The mapping run named by the benchmark configuration; it is not stored in git."""
    config = json.loads((NOTEBOOKS_DIR / "benchmarks/uqm/configs/e5-large-baseline.json").read_text(encoding="utf-8"))
    return (NOTEBOOKS_DIR / "benchmarks/semantic-mapping/results" / config["mapping_config"] / config["mapping_run"]
            / "semantic-mapping-results.json")


@unittest.skipUnless(saved_mapping_run().exists(), "Run the semantic-mapping benchmark first.")
class NotebookTests(unittest.TestCase):
    def test_build_notebook_runs_on_the_frozen_data(self):
        notebooks = NOTEBOOKS_DIR
        notebook = json.loads((notebooks / "benchmarks/uqm/00-build-cases.ipynb").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as destination:
            namespace = {}
            with patch("pathlib.Path.cwd", return_value=notebooks), contextlib.redirect_stdout(io.StringIO()):
                for cell in notebook["cells"]:
                    if cell["cell_type"] != "code":
                        continue
                    exec(compile("".join(cell["source"]), f"notebook:{cell['id']}", "exec"), namespace)
                    if re.search(r"^DATASET_DIR = ", "".join(cell["source"]), re.M):
                        namespace["DATASET_DIR"] = Path(destination)
            built, manifest = ub.load_cases(destination)
        self.assertEqual(manifest["statistics"]["cases"], len(built["cases"]))
        self.assertEqual(manifest["sources"]["checked_mapping_run"]["config_name"], "e5-large-baseline")
        self.assertEqual({c["split"] for c in built["cases"]}, {"development", "test"})

    def test_benchmark_notebook_runs_on_the_saved_cases(self):
        notebooks = NOTEBOOKS_DIR
        if not (notebooks / "benchmarks/uqm/datasets/uqm-cases.json").exists():
            self.skipTest("Run 00-build-cases.ipynb first.")
        notebook = json.loads((notebooks / "benchmarks/uqm/01-uqm-benchmark.ipynb").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as destination:
            namespace = {}
            with patch("pathlib.Path.cwd", return_value=notebooks), contextlib.redirect_stdout(io.StringIO()):
                for cell in notebook["cells"]:
                    if cell["cell_type"] != "code":
                        continue
                    exec(compile("".join(cell["source"]), f"notebook:{cell['id']}", "exec"), namespace)
                    if re.search(r"^RESULTS_ROOT = ", "".join(cell["source"]), re.M):
                        namespace["RESULTS_ROOT"] = Path(destination)
            saved = json.loads(namespace["results_path"].read_text(encoding="utf-8"))
            markdown = (namespace["results_path"].parent / "results.md").read_text(encoding="utf-8")
        self.assertEqual(saved["split"], "development")
        self.assertEqual({r["split"] for r in saved["records"]}, {"development"})
        self.assertEqual(saved["summary"]["overall"]["cases"], len(saved["records"]))
        self.assertIn("Without C4 Lead", markdown)
        # Deciding the status again with every check must reproduce the recorded status.
        contributions = {(c["variant"], c["check"]): c for c in saved["summary"]["contributions"]}
        for key in ("cases", "reliable_share", "correct_when_reliable", "incorrect_reliable_cases"):
            self.assertEqual(contributions["all", None][key], saved["summary"]["single_leader"][key])

    def test_limit_selection_notebook_runs_on_the_saved_cases(self):
        notebooks = NOTEBOOKS_DIR
        if not (notebooks / "benchmarks/uqm/datasets/uqm-cases.json").exists():
            self.skipTest("Run 00-build-cases.ipynb first.")
        policy = (notebooks / "shared/uqm/policy.json").read_bytes()
        notebook = json.loads((notebooks / "benchmarks/uqm/02-limit-selection.ipynb").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as destination:
            namespace = {}
            with patch("pathlib.Path.cwd", return_value=notebooks), contextlib.redirect_stdout(io.StringIO()):
                for cell in notebook["cells"]:
                    if cell["cell_type"] != "code":
                        continue
                    exec(compile("".join(cell["source"]), f"notebook:{cell['id']}", "exec"), namespace)
                    if re.search(r"^RESULTS_ROOT = ", "".join(cell["source"]), re.M):
                        namespace["RESULTS_ROOT"] = Path(destination)
            saved = json.loads(namespace["selection_path"].read_text(encoding="utf-8"))
            markdown = (namespace["selection_path"].parent / "results.md").read_text(encoding="utf-8")
        self.assertEqual({c["split"] for c in namespace["cases"]}, {"development"})
        self.assertTrue(all(w["correct_when_reliable"] >= saved["parameters"]["target"]
                            for w in saved["summary"]["selected"]["wordings"].values()))
        self.assertIn("## Current and selected thresholds", markdown)
        self.assertIn("## Misread absent symptoms (stress cases)", markdown)
        self.assertEqual(len(saved["summary"]["misread_denials"]), 12)
        self.assertEqual((notebooks / "shared/uqm/policy.json").read_bytes(), policy)


if __name__ == "__main__":
    unittest.main()
