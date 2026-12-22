"""Assess one case: run the checks, decide the status and suggest follow-up questions."""

from __future__ import annotations

from collections.abc import Mapping

from .checks import CHECKS
from .context import CaseContext, disease_summary
from .documents import SCHEMA_VERSION, validate_inputs
from .follow_up import suggest_follow_up
from .policy import load_policy
from .reasons import BLOCKING_SEVERITIES, by_severity

STATUSES = {
    "reliable": ("Reliable", "One disease clearly leads, and no check found a reason for doubt."),
    "uncertain": ("Uncertain", "A disease leads, but at least one check found a reason for doubt."),
    "cannot_distinguish": ("Cannot distinguish",
                           "Several diseases share the top score; the reported symptoms cannot tell them apart."),
    "insufficient_evidence": ("Insufficient evidence",
                              "No disease matches enough of the reported symptoms to be suggested."),
}


def decide_status(inference: Mapping, reasons: list[dict]) -> str:
    """No candidate, then a tie at the top, then any High or Medium reason; otherwise reliable."""
    if not inference["included"]:
        return "insufficient_evidence"
    if sum(disease["rank_best"] == 1 for disease in inference["included"]) > 1:
        return "cannot_distinguish"
    if any(reason["severity"] in BLOCKING_SEVERITIES for reason in reasons):
        return "uncertain"
    return "reliable"


def run_checks(ctx: CaseContext) -> tuple[list[dict], list[dict]]:
    """Run every check; return the reasons found and the outcome of each check."""
    reasons, outcomes = [], []
    for check in CHECKS:
        found = check.run(ctx)
        result = "not_checked" if found is None else "flagged" if found else "passed"
        outcomes.append({"check": check.id, "description": check.description, "result": result})
        reasons += found or []
    return by_severity(reasons), outcomes


def assess(trace: Mapping, inference: Mapping, *, knowledge: Mapping | None = None,
           policy: Mapping | None = None) -> dict:
    """Assess one case and return the UQM result document (without a timestamp).

    ``knowledge`` may contain ``symptom_disease_counts`` (symptom URI -> number
    of linked diseases) and ``symptom_weights`` (symptom label -> IC weight). By
    default it is read from ``inference["knowledge"]``, which notebook 03
    exports. Without counts, unexplained symptoms linked to no disease are not
    named; without weights, mapping reasons cannot be tested against the ranking
    and stay Medium.
    """
    policy = policy or load_policy()
    validate_inputs(trace, inference)
    if knowledge is None:
        knowledge = inference.get("knowledge")
    ctx = CaseContext.build(trace, inference, knowledge, policy)
    reasons, checks = run_checks(ctx)
    status = decide_status(inference, reasons)
    label, description = STATUSES[status]
    leading_uris = {disease["uri"] for disease in ctx.leading}
    return {
        "schema_version": SCHEMA_VERSION,
        "case_id": inference["case_id"],
        "inputs": {"mapping_sha256": inference["mapping"]["mapping_sha256"],
                   "inference_query_sha256": inference["inference"]["query_sha256"],
                   "knowledge_available": ctx.symptom_disease_counts is not None},
        "policy": {"version": policy["version"], "status": policy.get("status"),
                   "thresholds": dict(policy["thresholds"])},
        "status": status,
        "status_label": label,
        "status_description": description,
        "leading": [disease_summary(d) for d in ctx.leading],
        "alternatives": [disease_summary(d) for d in inference["included"] if d["uri"] not in leading_uris][:3],
        "reasons": reasons,
        "checks": checks,
        "follow_up": suggest_follow_up(ctx, reasons, status),
    }
