"""Offline checks for the Uncertainty Quantification Module."""

import contextlib
import copy
import hashlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from shared import uqm
from shared.paths import NOTEBOOKS_DIR
from shared.uqm import report as uqm_report


def match(text, kind, label, similarity=0.99, threshold=0.90, margin=0.10, decision="accepted"):
    return {"input_symptom": text, "kind": kind, "mapped_symptom": label, "mapped_uri": f"urn:{label}",
            "similarity": similarity, "applied_threshold": threshold, "mapping_margin": margin,
            "decision": decision,
            "candidates": [{"rank": 1, "label": label, "similarity": similarity},
                           {"rank": 2, "label": f"{label}-alt", "similarity": similarity - margin}]}


def disease(name, score, matched, missing, rank_best, rank_worst=None, blocking=()):
    rank_worst = rank_worst or rank_best
    total = len(matched) + len(missing)
    return {"uri": f"urn:{name}", "disease": name, "normalized_score": score, "total_score": score * total ** 0.5,
            "match_count": len(matched), "total_symptom_count": len(matched) + len(missing),
            "matched_symptoms": list(matched), "missing_symptoms": list(missing),
            "rank_best": rank_best, "rank_worst": rank_worst, "tie_size": rank_worst - rank_best + 1,
            "blocking_symptoms": list(blocking)}


def case(matches, included, excluded=(), conflicts=()):
    accepted = [m for m in matches if m["decision"] == "accepted"]
    trace = {"schema_version": "semantic-mapping-trace-v2", "case_id": "case-1", "matches": matches,
             "conflicting_uris": list(conflicts)}
    inference = {"schema_version": "disease-inference-result-v1", "case_id": "case-1",
                 "mapping": {"mapping_sha256": "0" * 64}, "inference": {"query_sha256": "1" * 64, "min_match": 2},
                 "inputs": {f"{kind}_symptoms": list(dict.fromkeys(
                     m["mapped_symptom"] for m in accepted if m["kind"] == kind)) for kind in ("present", "absent")},
                 "included": list(included), "excluded": list(excluded)}
    return trace, inference


def the_backache_case():
    """The pipeline example: the leader depends on an uncertain absent mapping."""
    matches = [match(s, "present", s) for s in ("abdominal pain", "rash", "fever", "chills")]
    matches.append(match("back pain", "absent", "backache", similarity=0.96, threshold=0.95, margin=0.0298))
    included = [disease("septicemic plague", 9.55, ["abdominal pain", "fever", "chills"], ["prostration"], 1),
                disease("ornithosis", 8.30, ["rash", "fever", "chills"], ["headache"], 2, 3),
                disease("Haverhill fever", 8.30, ["rash", "fever", "chills"], ["joint pain"], 2, 3)]
    excluded = [disease("Korean hemorrhagic fever", 10.42, ["fever", "abdominal pain"], ["backache"], 1,
                        blocking=["backache"])]
    return case(matches, included, excluded)


def ids(result):
    return {r["id"]: r["severity"] for r in result["reasons"]}


class StatusTests(unittest.TestCase):
    def test_uncertain_absent_mapping_that_changes_the_leader(self):
        result = uqm.assess(*the_backache_case())
        self.assertEqual(result["status"], "uncertain")
        self.assertEqual(result["reasons"][0]["id"], "exclusion_changes_leader")
        self.assertEqual(ids(result)["exclusion_changes_leader"], "high")
        self.assertEqual(ids(result)["uncertain_mapping"], "medium")
        self.assertEqual(ids(result)["small_lead"], "medium")
        self.assertEqual(ids(result)["unexplained_symptoms"], "low")
        self.assertEqual(result["follow_up"][0], {
            "type": "confirm_absent", "ask_about": ["back pain"],
            "why": "If this symptom is in fact present, Korean hemorrhagic fever would rank first."})
        asked = [f["ask_about"] for f in result["follow_up"]]
        self.assertIn(["headache"], asked)
        self.assertEqual(sum(f["ask_about"] == ["prostration"] for f in result["follow_up"]), 1)
        json.dumps(result, allow_nan=False)

    def test_clear_leader_with_confident_mappings_is_reliable(self):
        matches = [match(s, "present", s) for s in ("a", "b", "c")]
        result = uqm.assess(*case(matches, [disease("D", 10.0, ["a", "b", "c"], [], 1),
                                            disease("E", 5.0, ["a", "b"], ["x"], 2)]))
        self.assertEqual(result["status"], "reliable")
        self.assertEqual(result["reasons"], [])
        self.assertEqual(result["follow_up"], [])
        checks = {c["check"]: c["result"] for c in result["checks"]}
        self.assertEqual(list(checks), [check.id for check in uqm.CHECKS])
        self.assertEqual(set(checks.values()), {"passed"})

    def test_no_candidate_means_insufficient_evidence(self):
        result = uqm.assess(*case([match("a", "present", "a")], []))
        self.assertEqual(result["status"], "insufficient_evidence")
        self.assertEqual(result["reasons"], [])  # the status rule itself, not a check, reports it
        self.assertEqual(result["leading"], [])

    def test_identical_tied_profiles_are_a_knowledge_limit(self):
        matches = [match(s, "present", s) for s in ("a", "b")]
        tied = [disease("D1", 7.0, ["a", "b"], [], 1, 2), disease("D2", 7.0, ["a", "b"], [], 1, 2)]
        result = uqm.assess(*case(matches, tied))
        self.assertEqual(result["status"], "cannot_distinguish")
        self.assertEqual([f["type"] for f in result["follow_up"]], ["knowledge_limit"])

    def test_distinct_tied_profiles_suggest_distinguishing_symptoms(self):
        matches = [match(s, "present", s) for s in ("a", "b")]
        tied = [disease("D1", 7.0, ["a", "b"], ["x"], 1, 2), disease("D2", 7.0, ["a", "b"], ["y"], 1, 2)]
        result = uqm.assess(*case(matches, tied))
        self.assertEqual([(f["disease"], f["ask_about"]) for f in result["follow_up"]], [("D1", ["x"]), ("D2", ["y"])])


class CheckTests(unittest.TestCase):
    def reliable_case(self, extra_match=None, knowledge=None):
        matches = [match(s, "present", s) for s in ("a", "b", "c")]
        if extra_match:
            matches.append(extra_match)
        return uqm.assess(*case(matches, [disease("D", 10.0, ["a", "b", "c"], [], 1)]), knowledge=knowledge)

    def test_unrecognised_symptom_makes_the_result_uncertain(self):
        result = self.reliable_case(match("blurry", "present", "blurred vision", similarity=0.8, decision="abstained"))
        self.assertEqual(ids(result)["unrecognised_symptom"], "medium")
        self.assertEqual(result["status"], "uncertain")

    def unexplained_case(self):
        """Symptom z is recognised but linked to no disease, so the leader cannot explain it."""
        matches = [match(s, "present", s) for s in ("a", "b", "c", "z")]
        return case(matches, [disease("D", 10.0, ["a", "b", "c"], [], 1)])

    def test_unexplained_symptom_is_reported_but_not_decisive(self):
        result = uqm.assess(*self.unexplained_case())
        self.assertEqual(ids(result), {"unexplained_symptoms": "low"})
        self.assertEqual(result["reasons"][0]["evidence"]["symptoms"], ["z"])
        self.assertIsNone(result["reasons"][0]["evidence"]["linked_to_no_disease"])
        self.assertEqual(result["status"], "reliable")

    def test_unexplained_symptoms_linked_to_no_disease_are_named(self):
        trace, inference = self.unexplained_case()
        inference["knowledge"] = {"symptom_disease_counts": {"urn:a": 3, "urn:b": 2, "urn:c": 4, "urn:z": 0}}
        result = uqm.assess(trace, inference)
        self.assertTrue(result["inputs"]["knowledge_available"])
        reason = result["reasons"][0]
        self.assertEqual((reason["id"], reason["evidence"]["linked_to_no_disease"]), ("unexplained_symptoms", ["z"]))
        self.assertIn("Linked to no disease in the knowledge graph", reason["message"])

    def test_confident_exclusion_that_changes_the_leader_is_not_a_reason(self):
        matches = [match(s, "present", s) for s in ("a", "b", "c")] + [match("no z", "absent", "z")]
        result = uqm.assess(*case(matches, [disease("D", 10.0, ["a", "b", "c"], [], 1)],
                                  [disease("X", 12.0, ["a", "b", "c"], ["z"], 1, blocking=["z"])]))
        self.assertEqual(result["reasons"], [])
        self.assertEqual(result["status"], "reliable")

    def test_polarity_conflict_is_high(self):
        matches = [match(s, "present", s) for s in ("a", "b", "c")] + [match("no a", "absent", "a")]
        trace, inference = case(matches, [disease("D", 10.0, ["a", "b", "c"], [], 1)], conflicts=["urn:a"])
        result = uqm.assess(trace, inference)
        self.assertEqual(ids(result)["polarity_conflict"], "high")


class SensitivityTests(unittest.TestCase):
    """Mapping reasons are Medium only when another reading would change the leading disease."""

    def blurry_case(self, weight):
        matches = [match(s, "present", s) for s in ("a", "b", "c")]
        matches.append(match("blurry", "present", "blurred vision", similarity=0.8, decision="abstained"))
        trace, inference = case(matches, [disease("D", 10.0, ["a", "b", "c"], [], 1),
                                          disease("X", 5.0, ["a", "b"], ["blurred vision"], 2)])
        inference["knowledge"] = {"symptom_weights": {"blurred vision": weight}}
        return uqm.assess(trace, inference)

    def test_unrecognised_symptom_that_cannot_change_the_leader_is_low(self):
        result = self.blurry_case(1.0)
        self.assertEqual(ids(result), {"unrecognised_symptom": "low"})
        self.assertFalse(result["reasons"][0]["evidence"]["could_change_leader"])
        self.assertEqual(result["status"], "reliable")

    def test_unrecognised_symptom_that_could_change_the_leader_is_medium(self):
        result = self.blurry_case(10.0)
        reason = result["reasons"][0]
        self.assertEqual((reason["id"], reason["severity"]), ("unrecognised_symptom", "medium"))
        self.assertIn("Read as 'blurred vision', X would rank first.", reason["message"])
        self.assertEqual(result["status"], "uncertain")

    def test_unrecognised_symptoms_that_change_the_leader_together_are_medium(self):
        matches = [match(s, "present", s) for s in ("a", "b", "c")]
        matches += [match(text, "present", label, similarity=0.8, decision="abstained")
                    for text, label in (("blurry", "p"), ("dizzy", "q"))]
        trace, inference = case(matches, [disease("D", 10.0, ["a", "b", "c"], [], 1),
                                          disease("X", 8.0, ["a", "b"], ["p", "q"], 2)])
        # Each symptom alone lifts X to about 9.4; both together to about 10.7.
        inference["knowledge"] = {"symptom_weights": {"p": 2.5, "q": 2.5, "p-alt": 0.0, "q-alt": 0.0}}
        result = uqm.assess(trace, inference)
        self.assertEqual([r["severity"] for r in result["reasons"] if r["id"] == "unrecognised_symptom"],
                         ["low", "low"])
        together = next(r for r in result["reasons"] if r["id"] == "unrecognised_together")
        self.assertEqual((together["severity"], together["evidence"]["new_leader"]), ("medium", "X"))
        self.assertEqual(result["status"], "uncertain")

    def test_uncertain_reading_the_leader_depends_on_is_medium(self):
        matches = [match(s, "present", s) for s in ("a", "b")]
        matches.append(match("sort of c", "present", "c", similarity=0.91, margin=0.002))
        trace, inference = case(matches, [disease("D", 10.0, ["a", "b", "c"], [], 1),
                                          disease("E", 8.0, ["a", "b"], ["z"], 2)])
        inference["knowledge"] = {"symptom_weights": {"c": 5.0, "c-alt": 0.0}}
        reason = next(r for r in uqm.assess(trace, inference)["reasons"] if r["id"] == "uncertain_mapping")
        self.assertEqual(reason["severity"], "medium")
        self.assertIn("Without this reading, E would rank first.", reason["message"])

    def test_uncertain_absent_reading_that_unblocks_a_stronger_disease_stays_medium(self):
        trace, inference = the_backache_case()
        inference["knowledge"] = {"symptom_weights": {}}
        result = uqm.assess(trace, inference)
        self.assertEqual(ids(result)["uncertain_mapping"], "medium")
        self.assertIn("Korean hemorrhagic fever would rank first", next(
            r["message"] for r in result["reasons"] if r["id"] == "uncertain_mapping"))


class ValidationTests(unittest.TestCase):
    def test_mismatched_documents_are_rejected(self):
        trace, inference = the_backache_case()
        other = copy.deepcopy(inference)
        other["case_id"] = "case-2"
        with self.assertRaises(ValueError):
            uqm.assess(trace, other)
        other = copy.deepcopy(inference)
        other["inputs"]["absent_symptoms"] = []
        with self.assertRaises(ValueError):
            uqm.assess(trace, other)

    def test_policy_file_is_validated(self):
        policy = uqm.load_policy()
        self.assertEqual(policy["version"], "uqm-rules-v4")
        broken = copy.deepcopy(policy)
        broken["thresholds"].pop("small_relative_lead")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "policy.json"
            path.write_text(json.dumps(broken), encoding="utf-8")
            with self.assertRaises(ValueError):
                uqm.load_policy(path)


class PolarityLimitTests(unittest.TestCase):
    def test_absent_symptoms_have_their_own_thresholds(self):
        trace, inference = the_backache_case()
        policy = uqm.load_policy()

        def checks(**limits):
            changed = {**policy, "thresholds": {**policy["thresholds"], **limits}}
            return {c["check"]: c["result"] for c in uqm.assess(trace, inference, policy=changed)["checks"]}

        relaxed = {"borderline_acceptance": 0, "ambiguous_mapping_margin": 0}
        self.assertEqual(checks(**relaxed)["exclusions"], "flagged")
        self.assertEqual(checks(**{f"absent_{name}": 0 for name in relaxed})["exclusions"], "passed")


class ReportTests(unittest.TestCase):
    def test_every_status_renders(self):
        matches = [match(s, "present", s) for s in ("a", "b", "c")]
        tied = [disease("D1", 7.0, ["a", "b"], [], 1, 2), disease("D2", 7.0, ["a", "b"], [], 1, 2)]
        results = [uqm.assess(*the_backache_case()),
                   uqm.assess(*case(matches, [disease("D", 10.0, ["a", "b", "c"], [], 1)])),
                   uqm.assess(*case(matches, tied)),
                   uqm.assess(*case([match("a", "present", "a")], []))]
        self.assertEqual([r["status"] for r in results],
                         ["uncertain", "reliable", "cannot_distinguish", "insufficient_evidence"])
        for result in results:
            for render in (uqm_report.checks_html, uqm_report.status_html, uqm_report.follow_up_html):
                self.assertIn('class="nesy-result"', render(result))
        graded, decided = uqm_report.checks_html(results[0]), uqm_report.status_html(results[0])
        self.assertIn("Exclusion changes the leader", graded)
        self.assertIn("uncertain readings: back pain", graded)
        self.assertIn(">C6</th>", graded)
        self.assertIn("Yes: 1 High and 2 Medium.", decided)
        self.assertIn("Not reached: an earlier rule decided the status.", decided)
        self.assertIn("Yes: 2 diseases share the top score.", uqm_report.status_html(results[2]))
        self.assertIn("No symptom can help", uqm_report.follow_up_html(results[2]))
        policy = uqm.load_policy()
        steps, thresholds = uqm_report.steps_html(policy), uqm_report.thresholds_html(policy)
        self.assertIn("above its acceptance threshold (present symptoms 0.005, absent 0.02)", steps)
        self.assertEqual(steps.count("<tr"), 4 + 7 + 3 + 4 + 4)
        self.assertIn("fewer than 3 reported symptoms", thresholds)
        self.assertIn("less than 15% ahead", thresholds)
        self.assertIn("C6 Exclusions", thresholds)
        self.assertEqual([check.id for check in uqm.CHECKS], list(uqm_report.CHECK_CODES))
        self.assertEqual(thresholds.count("<tr"), 1 + 7)


class PipelineNotebookTests(unittest.TestCase):
    def execute(self, *, tamper=False):
        notebooks = NOTEBOOKS_DIR
        notebook = json.loads((notebooks / "pipeline/execution/04-uncertainty-quantification.ipynb")
                              .read_text(encoding="utf-8"))
        trace, inference = the_backache_case()
        trace_bytes = json.dumps(trace).encode("utf-8")
        inference["mapping"]["mapping_sha256"] = hashlib.sha256(b"other" if tamper else trace_bytes).hexdigest()
        inference["knowledge"] = {"symptom_disease_counts": {m["mapped_uri"]: 5 for m in trace["matches"]}}
        with tempfile.TemporaryDirectory() as destination:
            root = Path(destination)
            for name in ("mapping", "inference"):
                (root / name).mkdir()
            (root / "mapping" / "mapping_trace.json").write_bytes(trace_bytes)
            (root / "inference" / "inference_result.json").write_text(json.dumps(inference), encoding="utf-8")
            namespace = {}
            with patch("pathlib.Path.cwd", return_value=notebooks), contextlib.redirect_stdout(io.StringIO()):
                for cell in notebook["cells"]:
                    if cell["cell_type"] != "code":
                        continue
                    exec(compile("".join(cell["source"]), f"notebook:{cell['id']}", "exec"), namespace)
                    if re.search(r"^UQM_DIR = ", "".join(cell["source"]), re.M):
                        namespace.update(MAPPING_DIR=root / "mapping", INFERENCE_DIR=root / "inference",
                                         UQM_DIR=root / "uqm")
            return json.loads((root / "uqm" / "uqm_result.json").read_text(encoding="utf-8")), inference

    def test_export_contains_the_assessment_and_its_sources(self):
        result, inference = self.execute()
        self.assertEqual(result["schema_version"], "uqm-result-v1")
        self.assertEqual(result["status"], "uncertain")
        self.assertTrue(result["inputs"]["knowledge_available"])
        self.assertEqual(result["sources"]["inference_sha256"],
                         hashlib.sha256(json.dumps(inference).encode("utf-8")).hexdigest())
        self.assertEqual(result["follow_up"][0]["type"], "confirm_absent")
        expected = uqm.assess(*the_backache_case())
        self.assertEqual([r["id"] for r in result["reasons"]], [r["id"] for r in expected["reasons"]])
        self.assertIn("created_at", result)

    def test_inference_from_another_mapping_run_stops_the_notebook(self):
        with self.assertRaisesRegex(ValueError, "rerun notebook 03"):
            self.execute(tamper=True)


if __name__ == "__main__":
    unittest.main()
