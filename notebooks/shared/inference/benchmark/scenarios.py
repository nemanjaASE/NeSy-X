"""Build the benchmark test cases directly from the frozen snapshot.

Every disease with at least ``min_match`` symptoms becomes a target. Its own
symptom list is the input, complete or with symptoms removed. Removal does not
depend on any stored order: each symptom (or each pair of symptoms) is removed
once, and every resulting test case carries the weight ``1 / number of test
cases of that disease``. Summaries therefore give every disease equal weight.
"""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations

# Scenario name -> number of symptoms removed from the disease's list.
RANKING_SCENARIOS = {"full": 0, "drop_1": 1, "drop_2": 2}


def snapshot_ground_truth(snapshot: dict, *, min_match: int) -> list[dict]:
    """Diseases with at least ``min_match`` symptoms, with symptom URIs in sorted order."""
    return [{"target_uri": d["uri"], "target_label": d["label"], "symptoms": sorted(d["symptoms"])}
            for d in snapshot["diseases"] if len(d["symptoms"]) >= min_match]


def ranking_cases(truth: list[dict]) -> dict[str, list[dict]]:
    """Complete symptom lists, and lists with every single symptom or pair of symptoms removed.

    A disease enters a removal scenario only if it has more symptoms than are
    removed. Each case records the removed symptoms and its weight.
    """
    scenarios = {}
    for name, removed in RANKING_SCENARIOS.items():
        cases = []
        for number, item in enumerate(truth, 1):
            if len(item["symptoms"]) <= removed:
                continue
            variants = list(combinations(item["symptoms"], removed))
            for variant, dropped in enumerate(variants, 1):
                cases.append({"id": f"{name}-{number:04d}-{variant:03d}", "scenario": name,
                              "target_uri": item["target_uri"], "target_label": item["target_label"],
                              "present": [s for s in item["symptoms"] if s not in dropped], "absent": [],
                              "dropped": list(dropped), "weight": 1 / len(variants)})
        scenarios[name] = cases
    return scenarios


def exclusion_cases(truth: list[dict], *, min_shared_symptoms: int = 1, max_cases_per_disease: int = 3) -> list[dict]:
    """Negated-symptom cases: the target keeps its full list, and one symptom
    exclusive to a similar disease (sharing at least ``min_shared_symptoms``) is
    reported absent. By construction the target should survive and the similar
    disease should be excluded. Every choice is made in sorted order."""
    profiles = {item["target_uri"]: set(item["symptoms"]) for item in truth}
    labels = {item["target_uri"]: item["target_label"] for item in truth}
    index = defaultdict(set)
    for disease, symptoms in profiles.items():
        for symptom in symptoms:
            index[symptom].add(disease)
    cases = []
    for disease, symptoms in profiles.items():
        candidates = []
        for symptom in sorted(symptoms):
            for similar in sorted(index[symptom]):
                if similar == disease:
                    continue
                shared = symptoms & profiles[similar]
                exclusive = profiles[similar] - symptoms
                if len(shared) >= min_shared_symptoms and exclusive:
                    candidates.append((similar, min(exclusive), len(shared)))
        candidates.sort(key=lambda c: -c[2])
        seen = set()
        for similar, absent, shared in candidates:
            if similar in seen:
                continue
            seen.add(similar)
            cases.append({"id": f"exclusion-{len(cases) + 1:04d}", "scenario": "exclusion",
                          "target_uri": disease, "target_label": labels[disease],
                          "present": sorted(symptoms), "absent": [absent],
                          "expected_excluded_uri": similar, "expected_excluded_label": labels[similar],
                          "shared_count": shared})
            if len(seen) >= max_cases_per_disease:
                break
    return cases
