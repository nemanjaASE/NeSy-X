"""The brief: everything the LLM is told about a case.

It contains the conclusions of the UQM (status, reasons, follow-up questions,
leading disease and alternatives) and, from the inference result, the symptoms of
the diseases that the UQM names. Reasons are given as finished sentences, so the LLM
does not have to work out who said what. Similarities, thresholds, scores, severities and
fingerprints are left out: they do not help the reader and invite wrong statements.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from ..uqm.documents import INFERENCE_SCHEMA
from ..uqm.documents import SCHEMA_VERSION as UQM_SCHEMA
from ..uqm.reasons import BLOCKING_SEVERITIES

MAX_TIED = 5


def validate_inputs(inference: Mapping, result: Mapping, *, inference_sha256: str) -> None:
    """Require a UQM result that was computed from exactly this inference result."""
    if inference.get("schema_version") != INFERENCE_SCHEMA:
        raise ValueError(f"The inference result must use {INFERENCE_SCHEMA}.")
    if result.get("schema_version") != UQM_SCHEMA:
        raise ValueError(f"The uncertainty result must use {UQM_SCHEMA}.")
    if result["case_id"] != inference["case_id"] or result["sources"]["inference_sha256"] != inference_sha256:
        raise ValueError("uqm_result.json was not computed from the saved inference result; rerun notebook 04.")


def build_brief(inference: Mapping, result: Mapping) -> dict:
    """Combine the UQM result with the symptoms of the diseases it names."""
    profiles = {d["uri"]: d for d in inference["included"]}
    excluded = {d["disease"]: d for d in inference["excluded"]}
    present = inference["inputs"]["present_symptoms"]
    leading = [{**_disease(profiles[d["uri"]], present),
                "its_other_symptoms_the_patient_did_not_mention": list(profiles[d["uri"]]["missing_symptoms"])}
               for d in result["leading"][:MAX_TIED]]
    ruled_out = {r["evidence"]["excluded_disease"]: r["evidence"] for r in result["reasons"]
                 if r["id"] == "exclusion_changes_leader"}
    sentences = [(r["severity"] in BLOCKING_SEVERITIES, _sentence(r, bool(leading))) for r in result["reasons"]]
    return {
        "status": result["status_label"],
        "status_meaning": result["status_description"],
        "patient": {"has": list(present),
                    "denies": list(inference["inputs"]["absent_symptoms"])},
        "leading_diseases": leading,
        "further_diseases_with_the_same_score": max(0, len(result["leading"]) - MAX_TIED),
        "alternatives": [_disease(profiles[d["uri"]], present) for d in result["alternatives"]],
        "ruled_out_diseases": [{"disease": name, "patient_symptoms_it_explains": excluded[name]["matched_symptoms"],
                                "why_ruled_out": f"The patient denied {_quoted(*e['uncertain_readings'])}. "
                                                 + _understood(e["uncertain_readings"], e["blocking_symptoms"])}
                               for name, e in ruled_out.items()],
        "reasons_for_doubt": [sentence for blocking, sentence in sentences if blocking],
        "remarks": [sentence for blocking, sentence in sentences if not blocking],
        "possible_misunderstandings": _misunderstandings(result["reasons"]),
        "questions": [_question(q) for q in result["follow_up"]],
    }


def _disease(record: Mapping, present: Iterable[str]) -> dict:
    matched = list(record["matched_symptoms"])
    return {"disease": record["disease"], "patient_symptoms_it_explains": matched,
            "patient_symptoms_it_does_not_explain": [s for s in present if s not in matched]}


def _question(item: Mapping) -> dict:
    """A question of the UQM without the internal term that the text must not contain."""
    return {"ask_about": list(item["ask_about"]), "why": item["why"].replace("in the knowledge graph", "in the system")}


def _sentence(reason: Mapping, has_leader: bool) -> str:
    """One reason as a finished sentence, without measurements, severity or internal identifiers."""
    e = reason["evidence"]
    return {
        "unrecognised_symptom": lambda: (
            f"The patient {_said(e)} {_quoted(e['input_symptom'])}, but the system did not recognise it and did not "
            f"use it.{_effect(e, 'If it had been recognised')}"),
        "unrecognised_together": lambda: (
            f"The system did not recognise {_quoted(*e['symptoms'])}. If it had recognised all of them, "
            f"{_new_leader(e)}."),
        "uncertain_mapping": lambda: (
            f"The patient {_said(e)} {_quoted(e['input_symptom'])}. {_understood([e['input_symptom']], [e['mapped_symptom']])}"
            f"{_effect(e, 'If it was misunderstood')}"),
        "polarity_conflict": lambda: (
            f"The patient seems both to have and to deny the same symptom: {', '.join(e['symptoms'])}."),
        "small_lead": lambda: f"The leading disease is only slightly ahead of {' and '.join(e['next_diseases'])}.",
        "little_evidence": lambda: (
            f"Only a few symptoms support the leading disease: {', '.join(e['matched_symptoms'])}."),
        "exclusion_changes_leader": lambda: (
            f"{e['excluded_disease']} {'would rank above the leading disease' if has_leader else 'would be suggested'}, "
            f"but it was ruled out because the patient denied {_quoted(*e['uncertain_readings'])}. "
            f"{_understood(e['uncertain_readings'], e['blocking_symptoms'])}"),
        "unexplained_symptoms": lambda: (
            f"The leading disease does not explain these symptoms of the patient: {', '.join(e['symptoms'])}."),
    }[reason["id"]]()


def _said(evidence: Mapping) -> str:
    return "denied" if evidence["kind"] == "absent" else "reported"


def _quoted(*names: str) -> str:
    return " and ".join(f"'{name}'" for name in names)


def _understood(expressions: list[str], concepts: list[str]) -> str:
    """Name the direction of a possible misunderstanding: from the patient's words to the system's reading."""
    if [e.lower() for e in expressions] == [c.lower() for c in concepts]:
        return "The system is not sure that it understood this correctly."
    return f"The system understood this as {_quoted(*concepts)}, which may be a misunderstanding."


def _new_leader(evidence: Mapping) -> str:
    return f"{evidence['new_leader']} would rank first" if evidence.get("new_leader") else "no disease would be suggested"


def _effect(evidence: Mapping, condition: str) -> str:
    """What another reading of the symptom would change, when the UQM found that it could."""
    return f" {condition}, {_new_leader(evidence)}." if evidence.get("could_change_leader") else ""


def _misunderstandings(reasons: Iterable[Mapping]) -> list[dict]:
    """Expressions whose reading is uncertain, with the direction fixed for the LLM and for the checks."""
    return [{"patient_said": r["evidence"]["input_symptom"], "system_understood": r["evidence"]["mapped_symptom"]}
            for r in reasons if r["id"] == "uncertain_mapping"
            and r["evidence"]["input_symptom"].lower() != r["evidence"]["mapped_symptom"].lower()]
