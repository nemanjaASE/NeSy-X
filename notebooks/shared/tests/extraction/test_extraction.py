"""Offline checks of the symptom extraction stage and its benchmark; Ollama is replaced by prepared answers."""

import contextlib
import io
import json
import re
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from shared import extraction, ollama, paths
from shared.extraction import benchmark as eb
from shared.extraction.benchmark import report
from shared.extraction.benchmark.scoring import QUALIFIERS
from shared.files import read_json

DATASETS = paths.EXTRACTION_BENCHMARK_DIR / "datasets"
THESIS_TEST = paths.NOTEBOOKS_DIR / "pipeline/execution/tests/nlp-extraction-test"


def case(text="", present=(), absent=(), group="simple", case_id="C1", optional=()):
    return {"id": case_id, "group": group, "text": text, "present": list(present), "optional": list(optional),
            "absent": list(absent)}


def answer(present=(), absent=(), case_id="C1"):
    return {"id": case_id, "present": list(present), "absent": list(absent), "usable": True, "seconds": 1.0}


class AnswerTests(unittest.TestCase):
    def test_json_is_read_with_text_around_it(self):
        self.assertEqual(extraction.parse_answer('Sure:\n```json\n{"present": ["fever"], "absent": []}\n```'),
                         {"present": ["fever"], "absent": []})

    def test_unusable_answers_are_recognised(self):
        for text in ("", "fever", "{present: fever}", '{"present": ["fever"]}', '{"present": "fever", "absent": []}',
                     '{"present": [1], "absent": []}'):
            self.assertIsNone(extraction.parse_answer(text), text)

    def test_the_prompt_is_the_one_from_the_thesis(self):
        old = (THESIS_TEST / "prompts/symptom-extraction-prompt-1").read_text(encoding="utf-8")
        self.assertEqual(extraction.system_prompt("thesis-10"), old)

    def test_the_rules_and_the_examples_vary_separately(self):
        prompts = {name: extraction.system_prompt(name) for name in extraction.PROMPTS}
        examples = {name: re.findall(r"^Input: .+\nOutput: .+$", text, re.M) for name, text in prompts.items()}
        self.assertEqual({name: len(found) for name, found in examples.items()},
                         {"thesis-10": 10, "thesis-0": 0, "extended-12": 12, "revised-10": 10, "revised-0": 0})
        self.assertEqual(examples["thesis-10"], examples["revised-10"])
        self.assertTrue(prompts["revised-10"].startswith(prompts["revised-0"]))
        before, after = prompts["thesis-0"].split("OUTPUT REQUIREMENTS:")
        self.assertTrue(prompts["thesis-10"].startswith(before) and prompts["thesis-10"].endswith(after))
        self.assertNotIn("EXAMPLES", prompts["thesis-0"] + prompts["revised-0"])
        with self.assertRaises(ValueError):
            extraction.system_prompt("revised-3")

    def test_the_extended_prompt_only_adds_to_the_thesis_prompt(self):
        thesis = extraction.system_prompt("thesis-10").splitlines()
        added = [line for line in extraction.system_prompt("extended-12").splitlines() if line not in thesis]
        rest = iter(extraction.system_prompt("extended-12").splitlines())
        self.assertTrue(all(line in rest for line in thesis))
        self.assertEqual([line.split()[0] for line in added], ["10.", "Input:", "Output:", "Input:", "Output:"])

    def test_the_examples_use_names_from_the_ontology(self):
        labels = {c["label"].lower() for c in read_json(paths.MAPPING_BENCHMARK_DIR / "datasets/ontology-symptoms.json")}
        outputs = re.findall(r"^Output: (.+)$", extraction.system_prompt("extended-12"), re.M)
        self.assertEqual(len(outputs), 12)
        for output in map(extraction.parse_answer, outputs):
            self.assertLessEqual({*output["present"], *output["absent"]}, labels)


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.selection, cls.terms, cls.manifest = eb.load_cases(DATASETS, "selection")
        cls.evaluation, _, _ = eb.load_cases(DATASETS, "evaluation")

    def test_no_case_repeats_an_example_from_the_prompt(self):
        prompt = "\n".join(map(extraction.system_prompt, extraction.PROMPTS)).lower()
        for item in self.selection + self.evaluation:
            self.assertNotIn(item["text"].lower(), prompt)

    def test_selection_cases_differ_from_the_thesis_only_as_documented(self):
        old = {c["id"].replace("CANONICAL_", "SEL_"): c for c in read_json(THESIS_TEST / "symptom-extraction-test-data-en.json")}
        replaced = set(self.manifest["selection"]["replaced"]["ids"])
        self.assertEqual((len(self.selection), len(self.evaluation)), (160, 100))
        groups = Counter(c["group"] for c in self.selection)
        self.assertEqual(self.manifest["selection"]["groups"], groups)
        thesis = self.selection[:100]
        self.assertEqual({c["id"] for c in thesis}, set(old))
        changed = {c["id"] for c in thesis if c["id"] not in replaced and c["present"] != old[c["id"]]["expected"]}
        self.assertLessEqual(changed, set(self.manifest["selection"]["relabelled"]) | {"SEL_076"})
        self.assertEqual({c["id"] for c in thesis if c["text"] != old[c["id"]]["input"]}, replaced)

    def test_expected_symptoms_are_consistent(self):
        everything = self.selection + self.evaluation
        self.assertEqual(len({c["id"] for c in everything}), len(everything))
        self.assertEqual(len({c["text"].lower() for c in everything}), len(everything))
        for item in everything:
            self.assertFalse(set(item["present"]) & set(item["absent"]), item["id"])
            self.assertFalse(set(item["optional"]) & (set(item["present"]) | set(item["absent"])), item["id"])
            self.assertTrue({*item["present"], *item["optional"], *item["absent"]} <= set(self.terms), item["id"])
            self.assertIn(item["group"], report.GROUP_TEXT)

    def test_expected_symptoms_are_names_from_the_ontology(self):
        ontology = read_json(paths.MAPPING_BENCHMARK_DIR / "datasets/ontology-symptoms.json")
        labels = {c["label"].lower() for c in ontology}
        self.assertFalse({s for c in self.selection + self.evaluation for s in c["present"] + c["absent"]} - labels)

    def test_no_other_symptom_is_accepted_because_of_its_body_part(self):
        terms, table = eb.Terms(self.terms), {w for name, wordings in self.terms.items() for w in (name, *wordings)}
        labels = {c["label"].lower() for c in read_json(paths.MAPPING_BENCHMARK_DIR / "datasets/ontology-symptoms.json")}
        for label in labels - table:
            for expected in self.terms:
                if terms.resolve(label, [expected]) == expected:
                    self.assertIn(QUALIFIERS.sub("", label), {expected, *self.terms[expected]})

    def test_every_expected_symptom_is_scored_as_correct(self):
        terms = eb.Terms(self.terms)
        for item in self.selection + self.evaluation:
            score = eb.score_case(item, answer(item["present"], item["absent"], item["id"]), terms)
            self.assertEqual((score["f1"], score["reversed"]), (1.0, []), item["id"])
            with_optional = answer(item["present"] + item["optional"], item["absent"], item["id"])
            self.assertEqual(eb.score_case(item, with_optional, terms)["f1"], 1.0, item["id"])

    def test_a_changed_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            for path in DATASETS.glob("*.json"):
                (Path(folder) / path.name).write_bytes(path.read_bytes())
            (Path(folder) / "evaluation-cases.json").write_text("[]", encoding="utf-8")
            with self.assertRaises(ValueError):
                eb.load_cases(folder, "evaluation")


class ScoringTests(unittest.TestCase):
    terms = eb.Terms({"fever": ["pyrexia"], "headache": [], "severe headache": [], "blister": [],
                      "fatigue": ["exhaustion"], "exhaustion": ["fatigue"]})

    def score(self, expected, found):
        return eb.score_case(expected, found, self.terms)

    def test_wordings_plurals_and_intensity_are_accepted(self):
        result = self.score(case(present=["fever", "headache", "blister"]),
                            answer(["Pyrexia", "severe headache", "blisters."]))
        self.assertEqual(result["f1"], 1.0)

    def test_an_expected_intensity_must_be_kept(self):
        self.assertEqual(self.score(case(present=["severe headache"]), answer(["headache"]))["f1"], 0.0)

    def test_notes_values_and_body_parts_are_left_out(self):
        terms = eb.Terms({"fever": [], "headache": [], "paresthesia": ["tingling"], "rash": ["redness"], "arm weakness": [],
                          "weakness": [], "joint swelling": ["swelling"], "leg swelling": ["leg edema"], "backache": [],
                          "pain": []})
        same = {"fever (39.2°C)": "fever", "fever of 39.2 °C": "fever", "headache (splitting)": "headache",
                "paresthesia of the fingers": "paresthesia", "foot tingling": "paresthesia", "edema of legs": "leg swelling",
                "redness on arms and legs": "rash", "weakness of arms": "arm weakness"}
        for wording, expected in same.items():
            self.assertEqual(terms.resolve(wording, [expected]), expected, wording)
        different = {"temperature 38.7": "fever", "edema": "leg swelling", "foot swelling": "joint swelling",
                     "ankle rash": "rash", "hand weakness": "weakness", "arm weakness": "weakness", "flank pain": "backache",
                     "weakness": "arm weakness", "throat redness": "rash", "38.7": "fever"}
        for wording, expected in different.items():
            self.assertNotEqual(terms.resolve(wording, [expected]), expected, wording)

    def test_two_wordings_of_one_symptom_count_once(self):
        result = self.score(case(present=["headache"]), answer(["headache", "fever", "pyrexia"]))
        self.assertEqual(result["present_extra"], ["fever"])

    def test_the_exact_symptom_has_priority_over_an_equivalent_one(self):
        self.assertEqual(self.score(case(present=["fatigue", "exhaustion"]), answer(["exhaustion", "fatigue"]))["f1"], 1.0)

    def test_a_denied_symptom_reported_as_present_is_reversed(self):
        result = self.score(case(present=["headache"], absent=["fever"]), answer(["headache", "pyrexia"]))
        self.assertEqual(result["reversed"], ["fever"])
        self.assertEqual((result["present_extra"], result["absent_missed"]), (["fever"], ["fever"]))
        self.assertAlmostEqual(result["f1"], 0.5)

    def test_a_case_without_symptoms(self):
        self.assertEqual(self.score(case(), answer())["f1"], 1.0)
        self.assertEqual(self.score(case(), answer(["fever"]))["f1"], 0.0)

    def test_an_optional_symptom_does_not_change_the_score(self):
        expected = case(present=["headache"], optional=["fever"])
        self.assertEqual(self.score(expected, answer(["headache"]))["f1"], 1.0)
        self.assertEqual(self.score(expected, answer(["headache", "pyrexia"]))["f1"], 1.0)
        self.assertEqual(self.score(expected, answer(["pyrexia"]))["f1"], 0.0)
        self.assertEqual(self.score(expected, answer(["headache", "blister"]))["present_extra"], ["blister"])
        self.assertEqual(self.score(expected, answer(["headache"], ["fever"]))["absent_extra"], ["fever"])

    def test_a_run_must_cover_exactly_the_cases(self):
        run = {"model": {"name": "m"}, "answers": [answer(case_id="other")]}
        with self.assertRaises(ValueError):
            eb.score_run([case()], run, self.terms)


class ComparisonTests(unittest.TestCase):
    def runs(self, **answers):
        return [{"run_id": name, "model": {"name": name}, "gpu_share": 1.0, "answers": given}
                for name, given in answers.items()]

    def test_equal_models_are_not_clearly_different_and_a_bad_one_is(self):
        cases = [case(present=["fever"], case_id=f"C{i}") for i in range(30)]
        good = [answer(["fever"], case_id=c["id"]) for c in cases]
        bad = [answer([], case_id=c["id"]) for c in cases]
        result = eb.compare(cases, self.runs(a=good, b=good, c=bad), {"fever": []}, part="evaluation", cases_sha256="x")
        self.assertEqual([m["model"] for m in result["models"]], ["a", "b", "c"])
        self.assertEqual([m["clearly_behind"] for m in result["models"]], [False, False, True])

    def test_the_effects_of_the_rules_and_of_the_examples_are_separate(self):
        cases = [case(present=["fever"], case_id=f"C{i}", group="simple" if i < 15 else "long") for i in range(30)]
        good = [answer(["fever"], case_id=c["id"]) for c in cases]
        half = [answer(["fever"] if c["group"] == "simple" else [], case_id=c["id"]) for c in cases]
        runs = {"thesis-10": good, "thesis-0": half, "revised-10": good, "revised-0": half}
        result = eb.compare_prompts(cases, {p: self.runs(a=answers) for p, answers in runs.items()}, {"fever": []},
                                    part="selection", cases_sha256="x")
        self.assertEqual([(e["from"], e["to"], e["mean"]) for e in result["effects"]],
                         [("thesis-0", "revised-0", 0.0), ("thesis-10", "revised-10", 0.0),
                          ("thesis-0", "thesis-10", 0.5), ("revised-0", "revised-10", 0.5)])
        self.assertEqual(result["prompts"][1]["groups"], {"simple": 1.0, "long": 0.0})
        self.assertIn("| Ten examples, thesis rules | thesis-10 with thesis-0 | +0.500", report.prompts_markdown(result))

    def test_unmatched_wordings_do_not_name_the_models(self):
        cases = [case("I have a fever.", ["fever"])]
        result = eb.compare(cases, self.runs(secret=[answer(["hot"])]), {"fever": []}, part="evaluation", cases_sha256="x")
        listed = eb.unmatched_wordings(result, cases)
        self.assertEqual(listed[0]["wordings"], ["hot"])
        self.assertNotIn("secret", json.dumps(listed))


class FakeOllama:
    """Answers every case correctly, except that one answer is not valid JSON."""

    def __init__(self, cases, broken):
        self.answers = {c["text"]: json.dumps({"present": c["present"], "absent": c["absent"]}) for c in cases}
        self.answers[broken], self.requests = "I cannot help.", []

    def __call__(self, path, body=None, *, timeout=None):
        self.requests.append((path, body))
        if path == "/api/tags":
            return {"models": [{"name": "good:1b", "digest": "abc", "size": 10}]}
        if path == "/api/show":
            return {"details": {"parameter_size": "1B", "quantization_level": "Q4_K_M"}, "capabilities": ["thinking"]}
        if path == "/api/version":
            return {"version": "1"}
        if path == "/api/ps":
            return {"models": [{"name": "good:1b", "size": 10, "size_vram": 5}]}
        if path == "/api/chat":
            text = self.answers.get(body["messages"][1]["content"], "")
            return {"message": {"content": text}, "done_reason": "stop", "total_duration": 3e9, "load_duration": 1e9}
        return {}


class RunTests(unittest.TestCase):
    def test_a_failed_connection_is_an_error_and_not_an_empty_answer(self):
        with patch.object(ollama, "BASE_URL", "http://127.0.0.1:9"), self.assertRaises(ConnectionError):
            ollama.installed_models()

    def test_notebooks_run_the_models_and_compare_them(self):
        cases, _, _ = eb.load_cases(DATASETS, "selection")
        fake = FakeOllama(cases, broken=cases[0]["text"])
        with tempfile.TemporaryDirectory() as folder, patch.object(ollama, "request", fake):
            first = self.execute("01-run-models.ipynb", Path(folder), MODELS=["good:1b", "missing:1b"],
                                 PROMPTS=list(extraction.PROMPTS))
            run, path = first["saved"][0]
            self.assertEqual([r["prompt"] for r, _ in first["saved"]], list(extraction.PROMPTS))
            self.assertEqual(path.relative_to(folder).parts[:3], ("results", "selection", "good-1b"))
            self.assertEqual([a["usable"] for a in run["answers"]].count(False), 1)
            self.assertEqual((run["gpu_share"], run["answers"][0]["seconds"]), (0.5, 2.0))
            chats = [body for name, body in fake.requests if name == "/api/chat"]
            self.assertTrue(all(b["think"] is False and b["options"] == eb.OPTIONS for b in chats))
            self.assertEqual(fake.requests[-1], ("/api/generate", {"model": "good:1b", "keep_alive": 0}))
            second = self.execute("03-compare-models.ipynb", Path(folder))
            models = second["comparison"]["models"]
            self.assertEqual((len(models), models[0]["model"], models[0]["unusable"]), (1, "good:1b", 1))
            third = self.execute("02-compare-prompts.ipynb", Path(folder))
            self.assertEqual([r["prompt"] for r in third["comparison"]["rows"]], list(extraction.PROMPTS))
            self.assertEqual(third["comparison"]["prompts"][1]["change"]["mean"], 0.0)
            self.assertEqual([e["mean"] for e in third["comparison"]["effects"]], [0.0] * 5)
            self.assertEqual(set(third["comparison"]["prompts"][0]["groups"]), {c["group"] for c in cases})
            self.assertEqual(len(list(Path(folder).glob("comparisons/selection/*/comparison.md"))), 1)

    def test_the_pipeline_notebook_saves_the_symptoms_of_one_text(self):
        notebooks = paths.NOTEBOOKS_DIR / "pipeline/execution"
        source = "".join(line for c in read_json(notebooks / "01-nlp-llm.ipynb")["cells"] for line in c["source"])
        text = re.search(r'patient_text = "(.+)"', source).group(1)
        expected = case(text, ["headache", "fever"], ["sneezing"])
        with tempfile.TemporaryDirectory() as folder, patch.object(ollama, "request", FakeOllama([expected], broken="")):
            self.execute("01-nlp-llm.ipynb", Path(folder), notebooks, MODEL="good:1b")
            saved = read_json(Path(folder) / "results/extracted_symptoms.json")
            self.assertEqual((saved["present"], saved["absent"]), (["headache", "fever"], ["sneezing"]))
            self.assertEqual((saved["text"], saved["prompt"], saved["model"]["name"]), (text, "extended-12", "good:1b"))
        with tempfile.TemporaryDirectory() as folder, patch.object(ollama, "request", FakeOllama([expected], broken=text)):
            with self.assertRaises(ValueError):
                self.execute("01-nlp-llm.ipynb", Path(folder), notebooks, MODEL="good:1b")
            self.assertFalse((Path(folder) / "results").exists())

    def execute(self, name, folder, notebooks=paths.EXTRACTION_BENCHMARK_DIR, **overrides):
        notebook = json.loads((notebooks / name).read_text(encoding="utf-8"))
        namespace, redirected = {}, False
        with (patch("pathlib.Path.cwd", return_value=paths.NOTEBOOKS_DIR), contextlib.redirect_stdout(io.StringIO()),
              patch("IPython.display.display")):
            # Cells are found by content: nbstripout renumbers cell ids on commit.
            for cell in notebook["cells"]:
                if cell["cell_type"] != "code":
                    continue
                source = "".join(cell["source"]).replace('BENCHMARK_DIR / "results", PART', "RESULTS_DIR, PART")
                exec(compile(source, f"notebook:{cell['id']}", "exec"), namespace)
                if source.startswith(("MODEL", "PART")):
                    namespace.update(overrides, RESULTS_DIR=folder / "results")
                if source.count("NOTEBOOKS_DIR = next("):
                    namespace.update(RESULTS_DIR=folder / "results", COMPARISONS_DIR=folder / "comparisons")
                    redirected = True
                if not redirected and "NOTEBOOKS_DIR" in namespace:
                    self.fail("The results of the test would be written to the real folder.")
        return namespace


if __name__ == "__main__":
    unittest.main()
