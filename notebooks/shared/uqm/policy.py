"""The versioned rule limits of the UQM (``policy.json``)."""

from __future__ import annotations

import math
from numbers import Real
from pathlib import Path

from ..files import read_json

POLICY_PATH = Path(__file__).resolve().with_name("policy.json")

THRESHOLDS = {
    "borderline_acceptance": "The mapping of a present symptom is borderline when its similarity exceeds the acceptance "
                             "threshold by less than this.",
    "ambiguous_mapping_margin": "The mapping of a present symptom is ambiguous when the best candidate leads the second "
                                "by less than this.",
    "absent_borderline_acceptance": "As borderline_acceptance, for an absent symptom.",
    "absent_ambiguous_mapping_margin": "As ambiguous_mapping_margin, for an absent symptom.",
    "small_relative_lead": "The lead is small when (score 1st - score 2nd) / score 1st is below this.",
    "few_matched_symptoms": "The evidence is thin when the leading disease matches fewer symptoms than this.",
}


def load_policy(path: str | Path = POLICY_PATH) -> dict:
    """Load the rule version and limits, and reject missing or invalid values."""
    policy = read_json(path)
    if not isinstance(policy.get("version"), str) or not policy["version"]:
        raise ValueError("The UQM policy needs a version.")
    thresholds = policy.get("thresholds", {})
    if set(thresholds) != set(THRESHOLDS):
        raise ValueError(f"UQM thresholds must be exactly {sorted(THRESHOLDS)}.")
    for key, value in thresholds.items():
        if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value) or value < 0:
            raise ValueError(f"UQM threshold {key} must be a non-negative number.")
    if type(thresholds["few_matched_symptoms"]) is not int:
        raise ValueError("few_matched_symptoms must be an integer.")
    if type(policy.get("max_follow_up_symptoms")) is not int or policy["max_follow_up_symptoms"] < 1:
        raise ValueError("max_follow_up_symptoms must be a positive integer.")
    return policy
