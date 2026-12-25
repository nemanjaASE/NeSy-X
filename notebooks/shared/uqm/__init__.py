"""Uncertainty Quantification Module (UQM): how far can the result of one case be trusted?

The UQM sits between disease inference (pipeline notebook 03) and the XAI
explanation. It reads the semantic-mapping trace (notebook 02) and the inference
result (notebook 03), runs a fixed set of checks, and returns a status with the
reasons behind it and follow-up questions. It never changes the ranking and
does not turn scores into probabilities.

Every function is pure: dictionaries in, dictionaries out, without file,
model or database access, so the pipeline and the benchmark share them.

Modules
-------
``policy``       rule version and thresholds (``policy.json``)
``documents``    input/output schemas and input validation
``context``      values derived once per case
``sensitivity``  whether another reading of a finding would change the leader
``checks``       the seven checks
``follow_up``    follow-up questions
``assessment``   status decision and :func:`assess`
``report``       HTML reports for pipeline notebook 04
``benchmark``    the UQM benchmark
"""

from .assessment import STATUSES, assess, decide_status
from .checks import CHECKS, Check
from .documents import INFERENCE_SCHEMA, SCHEMA_VERSION, TRACE_SCHEMA, validate_inputs
from .policy import POLICY_PATH, THRESHOLDS, load_policy
from .reasons import SEVERITY_ORDER

__all__ = [
    "CHECKS", "Check", "INFERENCE_SCHEMA", "POLICY_PATH", "SCHEMA_VERSION", "SEVERITY_ORDER", "STATUSES",
    "THRESHOLDS", "TRACE_SCHEMA", "assess", "decide_status", "load_policy", "validate_inputs",
]
