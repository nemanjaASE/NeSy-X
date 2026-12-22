"""Everything the checks need to know about one case, derived once from the two input documents."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field


def profile(disease: Mapping) -> set[str]:
    """All symptoms of a disease in the knowledge graph (matched and missing)."""
    return set(disease["matched_symptoms"]) | set(disease["missing_symptoms"])


def rank_text(disease: Mapping) -> str:
    """The rank, or the rank interval of a tie group, e.g. ``2–3``."""
    if disease["rank_best"] == disease["rank_worst"]:
        return str(disease["rank_best"])
    return f"{disease['rank_best']}–{disease['rank_worst']}"


def disease_summary(disease: Mapping) -> dict:
    """The fields of a ranked disease copied into the UQM result."""
    return {"disease": disease["disease"], "uri": disease["uri"], "rank": rank_text(disease),
            "normalized_score": disease["normalized_score"]}


def mapping_problems(match: Mapping, thresholds: Mapping) -> list[str]:
    """Describe why an accepted mapping is uncertain; an empty list means it is not.

    Absent symptoms have their own limits: a misread present symptom changes a
    score, a misread absent symptom removes a disease from the ranking.
    """
    prefix = "absent_" if match["kind"] == "absent" else ""
    problems = []
    excess = match["similarity"] - match["applied_threshold"]
    if excess < thresholds[f"{prefix}borderline_acceptance"]:
        problems.append(f"similarity {match['similarity']:.3f} is only {excess:.3f} above the acceptance threshold "
                        f"{match['applied_threshold']:.2f}")
    margin = match.get("mapping_margin")
    if margin is not None and margin < thresholds[f"{prefix}ambiguous_mapping_margin"]:
        runner_up = match["candidates"][1]
        problems.append(f"the next candidate '{runner_up['label']}' is only {margin:.3f} lower")
    return problems


@dataclass(frozen=True)
class CaseContext:
    """One case as seen by the checks: the documents, the policy and values derived from them."""

    trace: Mapping
    inference: Mapping
    knowledge: Mapping
    policy: Mapping
    leading: list[Mapping]
    following: list[Mapping]
    accepted: list[Mapping]
    _problems: dict[int, list[str]] = field(repr=False)

    @classmethod
    def build(cls, trace: Mapping, inference: Mapping, knowledge: Mapping | None, policy: Mapping) -> CaseContext:
        included = inference["included"]
        leading = [d for d in included if d["rank_best"] == 1]
        following = [d for d in included if leading and d["rank_best"] > leading[0]["rank_worst"]]
        accepted = [m for m in trace["matches"] if m["decision"] == "accepted"]
        problems = {id(m): mapping_problems(m, policy["thresholds"]) for m in accepted}
        return cls(trace, inference, knowledge or {}, policy, leading, following, accepted, problems)

    @property
    def thresholds(self) -> Mapping:
        return self.policy["thresholds"]

    @property
    def min_match(self) -> int:
        return self.inference["inference"]["min_match"]

    @property
    def leader(self) -> Mapping | None:
        """The single leading disease, or None when no disease or several diseases share the top score."""
        return self.leading[0] if len(self.leading) == 1 else None

    @property
    def present_symptoms(self) -> list[str]:
        return self.inference["inputs"]["present_symptoms"]

    @property
    def reported_symptoms(self) -> set[str]:
        return set(self.present_symptoms) | set(self.inference["inputs"]["absent_symptoms"])

    @property
    def symptom_weights(self) -> Mapping | None:
        return self.knowledge.get("symptom_weights")

    @property
    def symptom_disease_counts(self) -> Mapping | None:
        return self.knowledge.get("symptom_disease_counts")

    def unrecognised(self) -> list[Mapping]:
        return [m for m in self.trace["matches"] if m["decision"] != "accepted"]

    def problems(self, match: Mapping) -> list[str]:
        """Why an accepted mapping is uncertain (empty when it is not)."""
        return self._problems[id(match)]
