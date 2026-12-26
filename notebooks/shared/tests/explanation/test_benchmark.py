"""Offline checks of the explanation benchmark; the LLM is replaced by prepared answers."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from shared import explanation, ollama, paths
from shared.explanation import benchmark as eb
from shared.explanation.benchmark import build, report, runs
from shared.files import read_json
from shared.tests.explanation.test_explanation import good_text, the_case

BENCHMARK_DIR = paths.EXPLANATION_BENCHMARK_DIR
DATASETS_DIR = BENCHMARK_DIR / "datasets"


def make_cases(count=4):
    inference, result = the_case()
    brief = explanation.build_brief(inference, result)
    vocabulary = sorted(explanation.build_vocabulary(inference))
    return [{"id": f"S{n:03d}", "status": brief["status"], "brief": brief, "vocabulary": vocabulary}
            for n in range(1, count + 1)]


def run_with(cases, answers, model="model:1b"):
    """Run a stand-in for the model that returns ``answers`` one after another."""
    queue = iter(["{}", *answers])
    with patch.object(ollama, "describe", return_value={"name": model, "has_thinking_mode": False}), \
         patch.object(ollama, "gpu_share", return_value=1.0), patch.object(ollama, "unload") as unload, \
         patch.object(runs, "connect", return_value=lambda messages: next(queue)):
        run = eb.run_model(model, cases, part="selection", cases_sha256="sha")
    unload.assert_called_once_with(model)
    return run


class DatasetTests(unittest.TestCase):
    def test_saved_sets_are_balanced_and_share_no_case(self):
        used, briefs = [], []
        for part, count in build.PER_STATUS.items():
            cases, diseases, _ = eb.load_cases(DATASETS_DIR, part)
            by_status = [case["status"] for case in cases]
            self.assertEqual({by_status.count(s) for s in set(by_status)}, {count})
            self.assertEqual(len(set(by_status)), 4)
            self.assertTrue(all(case["status"] == case["brief"]["status"] for case in cases))
            self.assertTrue({d["disease"].lower() for c in cases for d in c["brief"]["leading_diseases"]} <= set(diseases))
            used += [case["uqm_case"] for case in cases]
            briefs += [json.dumps(case["brief"], sort_keys=True) for case in cases]
        self.assertEqual(len(used), len(set(used)))
        self.assertEqual(len(briefs), len(set(briefs)))

    def test_the_input_contains_nothing_that_the_checks_forbid(self):
        from shared.explanation import checks
        for part in eb.PARTS:
            for case in eb.load_cases(DATASETS_DIR, part)[0]:
                texts = [*case["brief"]["reasons_for_doubt"], *case["brief"]["remarks"], case["brief"]["status_meaning"],
                         *(q["why"] for q in case["brief"]["questions"]),
                         *(d["why_ruled_out"] for d in case["brief"]["ruled_out_diseases"])]
                for pattern in (checks._INTERNAL_TERMS, checks._NUMBER, checks._RATING):
                    self.assertIsNone(pattern.search(" ".join(texts)), case["id"])

    def test_a_changed_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            for path in DATASETS_DIR.iterdir():
                (Path(folder) / path.name).write_bytes(path.read_bytes())
            (Path(folder) / "selection-cases.json").write_text("[]", encoding="utf-8")
            with self.assertRaises(ValueError):
                eb.load_cases(folder, "selection")

    def test_choice_uses_every_target_once_and_covers_rare_reasons(self):
        candidates = [{"status": status, "reasons": ["rare"] if n == 0 else ["common"], "target": f"{status}{n // 2}",
                       "brief": {"n": f"{status}{n}"}} for status in ("A", "B") for n in range(20)]
        chosen = build.choose(candidates, per_status=4)
        for picked in chosen.values():
            self.assertEqual(len({c["target"] for c in picked}), 4)
            self.assertIn(["rare"], [c["reasons"] for c in picked])
        parts = build.divide(chosen, {"selection": 3, "reading": 1})
        self.assertEqual({part: len(cases) for part, cases in parts.items()}, {"selection": 6, "reading": 2})
        with self.assertRaises(ValueError):
            build.choose(candidates, per_status=11)


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.cases = make_cases()
        self.good = json.dumps(good_text(self.cases[0]["brief"]))
        self.bad = json.dumps({**good_text(self.cases[0]["brief"]), "reliability": "The result is certain."})

    def test_outcomes_follow_the_attempts(self):
        run = run_with(self.cases, [self.good, self.bad, self.good, *[self.bad] * 3, "no json", self.good])
        scores = eb.score_run(self.cases, run, [])
        self.assertEqual([(s["outcome"], s["attempts"]) for s in scores],
                         [("first", 1), ("corrected", 2), ("failed", 3), ("corrected", 2)])
        self.assertEqual([s["first_kinds"] for s in scores], [[], ["status"], ["status"], ["unusable"]])
        self.assertEqual(scores[2]["final_kinds"], ["status"])

    def test_an_invented_disease_is_found_although_the_pipeline_does_not_know_it(self):
        text = {**good_text(self.cases[0]["brief"]), "alternatives": good_text(self.cases[0]["brief"])["alternatives"]
                + " Leprosy is possible."}
        run = run_with(self.cases[:1], [json.dumps(text)])
        self.assertEqual(run["texts"][0]["problems"], [])
        score = eb.score_run(self.cases[:1], run, ["leprosy"])[0]
        self.assertEqual((score["outcome"], score["final_kinds"]), ("failed", ["added"]))

    def test_every_message_of_the_checks_has_a_kind(self):
        import inspect

        from shared.explanation import checks
        source = inspect.getsource(checks.find_problems)
        self.assertEqual(source.count("problems.append(") + source.count("return ["), 10)
        for kind, words in eb.PROBLEM_KINDS.items():
            self.assertTrue(all(word in source or word == "not a JSON object" for word in words), kind)
        self.assertEqual(set(report.KIND_TEXT), set(eb.PROBLEM_KINDS))

    def test_a_run_on_other_cases_is_rejected(self):
        run = run_with(self.cases, [self.good] * 4)
        with self.assertRaises(ValueError):
            eb.score_run(self.cases[:3], run, [])


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.cases = make_cases(20)
        good = good_text(self.cases[0]["brief"])
        self.good, bad = json.dumps(good), json.dumps({**good, "summary": "One disease leads."})
        self.runs = [run_with(self.cases, [bad, self.good] * 20, "weak:1b"),
                     run_with(self.cases, [self.good] * 20, "strong:1b")]

    def test_models_are_ordered_by_the_first_attempt(self):
        comparison = eb.compare(self.cases, self.runs, [], part="selection", cases_sha256="sha")
        strong, weak = comparison["models"]
        self.assertEqual((strong["model"], strong["outcomes"]["first"], weak["outcomes"]["corrected"]), ("strong:1b", 20, 20))
        self.assertTrue(weak["clearly_behind"])
        self.assertFalse(strong["clearly_behind"])
        self.assertLess(strong["first_interval"][0], 1)
        self.assertEqual(weak["first_problems"]["leading"], 20)
        self.assertEqual(weak["final_problems"]["leading"], 0)

    def test_only_runs_with_the_current_cases_and_prompt_are_used(self):
        with tempfile.TemporaryDirectory() as folder:
            for run in self.runs:
                eb.save_run(folder, run)
            eb.save_run(folder, {**self.runs[0], "run_id": "old", "model": {"name": "old:1b"}, "prompt_sha256": "x"})
            found = eb.latest_runs(folder, "selection", cases_sha256="sha")
            self.assertEqual([run["model"]["name"] for run in found], ["strong:1b", "weak:1b"])
            self.assertEqual(eb.latest_runs(folder, "selection", cases_sha256="other"), [])
            with self.assertRaises(FileExistsError):
                eb.save_run(folder, self.runs[0])


class NotebookTests(unittest.TestCase):
    def test_both_notebooks_run_in_a_temporary_folder(self):
        import IPython.display

        cases, _, _ = eb.load_cases(DATASETS_DIR, "selection")
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "datasets").mkdir()
            for path in DATASETS_DIR.iterdir():
                (Path(folder) / "datasets" / path.name).write_bytes(path.read_bytes())
            with patch.object(paths, "EXPLANATION_BENCHMARK_DIR", Path(folder)), \
                 patch.object(IPython.display, "display"), contextlib.redirect_stdout(io.StringIO()), \
                 patch.object(ollama, "installed_models", return_value=["gemma4:12b", "qwen3.5:9b"]), \
                 patch.object(ollama, "describe", side_effect=lambda m: {"name": m, "has_thinking_mode": False}), \
                 patch.object(ollama, "gpu_share", return_value=1.0), patch.object(ollama, "unload"), \
                 patch.object(ollama, "chat", return_value={"text": "{}"}):
                spaces = []
                for name in ("01-run-models.ipynb", "02-compare-models.ipynb"):
                    spaces.append({"__name__": "__main__"})
                    for cell in read_json(BENCHMARK_DIR / name)["cells"]:
                        if cell["cell_type"] == "code":
                            exec(compile("".join(cell["source"]), name, "exec"), spaces[-1])
            self.assertEqual(len(spaces[0]["saved"]), 2)
            self.assertEqual([m["outcomes"]["failed"] for m in spaces[1]["comparison"]["models"]], [len(cases)] * 2)
            self.assertEqual(len(list(Path(folder).glob("comparisons/selection/*/comparison.*"))), 2)


if __name__ == "__main__":
    unittest.main()
