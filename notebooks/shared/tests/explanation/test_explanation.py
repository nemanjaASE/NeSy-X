"""Offline checks of the explanation stage; the LLM is replaced by prepared answers."""

import contextlib
import copy
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from shared import explanation, ollama, uqm
from shared.explanation import report
from shared.files import sha256_file
from shared.paths import NOTEBOOKS_DIR
from shared.tests.uqm.test_assessment import the_backache_case


def the_case():
    """The inference result and UQM result in which an uncertain denial rules out the strongest disease."""
    trace, inference = the_backache_case()
    result = {**uqm.assess(trace, inference), "sources": {"inference_sha256": "sha"}}
    return inference, result


def good_text(brief):
    leader = brief["leading_diseases"][0]
    return {
        "summary": f"{leader['disease']} leads. The status is {brief['status']}.",
        "why_this_result": "It explains " + ", ".join(leader["patient_symptoms_it_explains"]) + ".",
        "reliability": f"The status is {brief['status']}: the denial may have been misunderstood.",
        "alternatives": brief["ruled_out_diseases"][0]["disease"] + " was ruled out.",
        "next_steps": "Ask about " + brief["questions"][0]["ask_about"][0] + ".",
    }


class BriefTests(unittest.TestCase):
    def test_brief_keeps_the_conclusions_and_drops_measurements(self):
        inference, result = the_case()
        brief = explanation.build_brief(inference, result)
        self.assertEqual(brief["status"], "Uncertain")
        self.assertEqual(len(brief["reasons_for_doubt"]), sum(r["severity"] != "low" for r in result["reasons"]))
        self.assertEqual(len(brief["remarks"]), sum(r["severity"] == "low" for r in result["reasons"]))
        self.assertEqual([q["ask_about"] for q in brief["questions"]], [q["ask_about"] for q in result["follow_up"]])
        self.assertIsNone(re.search(r"\d\.\d", json.dumps(brief)))
        self.assertNotIn("exclusion_changes_leader", json.dumps(brief))

    def test_a_denied_expression_is_never_described_as_reported(self):
        brief = explanation.build_brief(*the_case())
        about = [r for r in brief["reasons_for_doubt"] if "back pain" in r]
        self.assertTrue(about)
        self.assertTrue(all("denied 'back pain'" in r and "reported 'back pain'" not in r for r in about))
        self.assertEqual(brief["possible_misunderstandings"],
                         [{"patient_said": "back pain", "system_understood": "backache"}])

    def test_every_reason_of_the_uqm_can_be_described(self):
        from shared.explanation.brief import _sentence
        from shared.uqm.checks import REASON_CHECK
        evidence = {"input_symptom": "x", "kind": "present", "mapped_symptom": "y", "symptoms": ["x"],
                    "new_leader": None, "next_diseases": ["D"], "matched_symptoms": ["x"], "excluded_disease": "D",
                    "blocking_symptoms": ["y"], "uncertain_readings": ["x"], "could_change_leader": True}
        for reason in REASON_CHECK:
            for has_leader in (True, False):
                self.assertTrue(_sentence({"id": reason, "severity": "low", "evidence": evidence}, has_leader))

    def test_results_of_different_runs_are_rejected(self):
        inference, result = the_case()
        explanation.validate_inputs(inference, result, inference_sha256="sha")
        with self.assertRaises(ValueError):
            explanation.validate_inputs(inference, result, inference_sha256="other")


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.inference, result = the_case()
        self.brief = explanation.build_brief(self.inference, result)
        self.vocabulary = explanation.build_vocabulary(self.inference) | {"yellow fever", "fever", "cough"}
        self.text = good_text(self.brief)

    def problems(self, **changes):
        return explanation.find_problems({**self.text, **changes}, self.brief, self.vocabulary)

    def test_a_faithful_text_passes(self):
        self.assertEqual(self.problems(), [])

    def test_unfaithful_texts_are_found(self):
        cases = {
            "must state the status": {"reliability": "The result is certain."},
            "must name": {"summary": "One disease leads."},
            "ruled-out disease": {"alternatives": "There are none."},
            "first question": {"next_steps": "Ask nothing."},
            "missing or empty": {"alternatives": " "},
            "removed: yellow fever": {"why_this_result": "It could be yellow fever."},
            "removed: cough": {"why_this_result": "The patient has a cough."},
            "scores or percentages": {"why_this_result": "The score is 9.55."},
            "internal terms": {"why_this_result": "See small_lead."},
            "rate the reasons": {"why_this_result": "A high-importance issue remains."},
            "wrong way round": {"why_this_result": "The patient denies backache, which the system may have "
                                                   "misunderstood as back pain."},
        }
        for expected, change in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, " ".join(self.problems(**change)))


    def test_a_misunderstanding_told_the_right_way_round_passes(self):
        for sentence in ("The denial of back pain may have been misunderstood as backache.",
                         "It was ruled out because of backache; back pain may have been misunderstood as backache.",
                         "The patient's 'back pain' was taken to mean 'backache'."):
            with self.subTest(sentence):
                self.assertEqual(self.problems(why_this_result=sentence), [])


class GenerationTests(unittest.TestCase):
    def setUp(self):
        self.inference, self.result = the_case()
        self.brief = explanation.build_brief(self.inference, self.result)
        self.vocabulary = explanation.build_vocabulary(self.inference)

    def write(self, answers, **options):
        self.calls, answers = [], iter(answers)

        def complete(messages):
            self.calls.append(copy.deepcopy(messages))
            return next(answers)

        return explanation.write_explanation(complete, self.brief, self.vocabulary, **options)

    def test_problems_are_returned_to_the_llm(self):
        good = good_text(self.brief)
        bad = json.dumps({**good, "reliability": "All is well."})
        written = self.write([bad, "```json\n" + json.dumps(good) + "\n```"])
        self.assertEqual((written["problems"], written["attempts"], written["text"]), ([], 2, good))
        self.assertIn("must state the status", self.calls[1][-1]["content"])

    def test_a_text_that_never_passes_is_kept_with_its_problems(self):
        good = good_text(self.brief)
        written = self.write(["no JSON", json.dumps({**good, "reliability": "All is well."})], max_attempts=2)
        self.assertEqual(len(written["problems"]), 1)
        self.assertEqual(written["text"]["reliability"], "All is well.")
        document = explanation.build_document(self.result, written, provider="local", model="m",
                                              sources={"uqm_sha256": "x"})
        self.assertFalse(document["verification"]["passed"])
        self.assertIn("do not use this text", report.explanation_html(document))
        unreadable = self.write(["no", "no"], max_attempts=2)
        self.assertIsNone(unreadable["text"])
        report.explanation_html({**document, "text": None})

    def test_unknown_provider_and_missing_key_are_rejected(self):
        with self.assertRaises(ValueError):
            explanation.connect("other", "m")
        with self.assertRaises(ValueError):
            explanation.connect("groq", "m", api_key=None)

    def test_a_local_model_does_not_think_and_has_room_for_the_whole_conversation(self):
        sent = []

        def fake(path, body=None, **_):
            sent.append(body)
            return {"/api/tags": {"models": [{"name": "m:1", "digest": "d", "size": 1}]}, "/api/version": {"version": "1"},
                    "/api/show": {"details": {}, "capabilities": ["thinking"]}, "/api/chat": {"message": {"content": "{}"}}}[path]

        with patch.object(ollama, "request", fake):
            self.assertEqual(explanation.connect("local", "m:1")([{"role": "user", "content": "x"}]), "{}")
        self.assertEqual((sent[-1]["think"], sent[-1]["format"], sent[-1]["options"]["num_ctx"]), (False, "json", 8192))


class PipelineNotebookTests(unittest.TestCase):
    def test_notebook_saves_the_explanation_without_changing_the_uqm_result(self):
        notebook = json.loads((NOTEBOOKS_DIR / "pipeline/execution/05-xai-llm.ipynb").read_text(encoding="utf-8"))
        inference, result = the_case()
        answer = json.dumps(good_text(explanation.build_brief(inference, result)))
        with tempfile.TemporaryDirectory() as destination:
            root, namespace = Path(destination), {}
            inference_path = root / "inference_result.json"
            inference_path.write_text(json.dumps(inference), encoding="utf-8")
            result["sources"]["inference_sha256"] = sha256_file(inference_path)
            (root / "uqm_result.json").write_text(json.dumps(result), encoding="utf-8")
            with (patch("pathlib.Path.cwd", return_value=NOTEBOOKS_DIR), contextlib.redirect_stdout(io.StringIO()),
                  patch("dotenv.load_dotenv"), patch.object(explanation, "connect", return_value=lambda _: answer),
                  patch.object(ollama, "request", return_value={})):
                # Cells are found by content: nbstripout renumbers cell ids on commit.
                for cell in notebook["cells"]:
                    if cell["cell_type"] != "code":
                        continue
                    source = "".join(cell["source"])
                    exec(compile(source, f"notebook:{cell['id']}", "exec"), namespace)
                    if "EXPLANATION_DIR = paths.EXPLANATION_RESULTS_DIR" in source:
                        namespace.update(INFERENCE_DIR=root, UQM_DIR=root, EXPLANATION_DIR=root / "out")
                    elif "EXPLANATION_DIR" in namespace:
                        self.assertEqual(namespace["EXPLANATION_DIR"], root / "out")
            saved = json.loads((root / "out" / "explanation.json").read_text(encoding="utf-8"))
        self.assertTrue(saved["verification"]["passed"])
        for key, value in saved["from_uqm"].items():
            self.assertEqual(value, result[key])

    def test_every_pipeline_notebook_opens_with_its_input_output_visual(self):
        for path in sorted((NOTEBOOKS_DIR / "pipeline/execution").glob("0*.ipynb")):
            first = "".join(json.loads(path.read_text(encoding="utf-8"))["cells"][0]["source"])
            sources = re.findall(r'<img src="([^"]+)"', first)
            self.assertEqual(len(sources), 1, path.name)
            self.assertIn(f"pipeline-{path.name[:2]}-", sources[0])
            self.assertTrue((path.parent / sources[0]).resolve().is_file(), sources[0])


if __name__ == "__main__":
    unittest.main()
