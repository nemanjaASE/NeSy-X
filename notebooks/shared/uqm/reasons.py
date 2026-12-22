"""Reasons for doubt: the unit every check produces."""

from __future__ import annotations

SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2}
BLOCKING_SEVERITIES = frozenset({"high", "medium"})


def make_reason(reason_id: str, severity: str, message: str, **evidence) -> dict:
    """A reason as stored in the UQM result: identifier, severity, readable message and evidence."""
    if severity not in SEVERITY_ORDER:
        raise ValueError(f"Unknown severity: {severity!r}.")
    return {"id": reason_id, "severity": severity, "message": message, "evidence": evidence}


def by_severity(reasons: list[dict]) -> list[dict]:
    """Reasons ordered from the most to the least severe, keeping the check order within a level."""
    return sorted(reasons, key=lambda reason: SEVERITY_ORDER[reason["severity"]])
