"""Schemas of the documents the UQM reads and writes, and the check that inputs belong together."""

from __future__ import annotations

from collections.abc import Mapping

SCHEMA_VERSION = "uqm-result-v1"
TRACE_SCHEMA = "semantic-mapping-trace-v2"
INFERENCE_SCHEMA = "disease-inference-result-v1"


def validate_inputs(trace: Mapping, inference: Mapping) -> None:
    """Require both documents to describe the same case and the same accepted symptoms."""
    if trace.get("schema_version") != TRACE_SCHEMA:
        raise ValueError(f"The mapping trace must use {TRACE_SCHEMA}.")
    if inference.get("schema_version") != INFERENCE_SCHEMA:
        raise ValueError(f"The inference result must use {INFERENCE_SCHEMA}.")
    if trace.get("case_id") != inference.get("case_id"):
        raise ValueError("The mapping trace and the inference result belong to different cases.")
    for kind in ("present", "absent"):
        accepted = {m["mapped_symptom"] for m in trace["matches"] if m["kind"] == kind and m["decision"] == "accepted"}
        if accepted != set(inference["inputs"][f"{kind}_symptoms"]):
            raise ValueError(f"Accepted {kind} symptoms differ between the mapping trace and the inference result.")
