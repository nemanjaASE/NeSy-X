"""Stress cases: a truthful denial that the mapping misreads as a symptom of the target disease.

In the ordinary cases a denied symptom never rules out the target. Here it does:
the patient denies a symptom the target does not have, and the mapping run reads
the expression as one that it has. The target is then excluded and any single
leader is wrong, so the UQM must not mark the result Reliable.

Two variants separate the checks that can notice it:

- ``reported``: all symptoms of the target are given, so the misread symptom is
  reported both present and absent (C3).
- ``unreported``: the misread symptom was not mentioned, so only the uncertain
  reading itself can reveal the error (C2 and C6).

These cases are selected *because* the mapping fails, so they depend on the
mapping run and say nothing about how often such errors occur. They are kept out
of the ordinary cases and their summaries.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from .limits import with_limits
from .runner import Evaluator
from .summary import single_leader

VARIANTS = ("reported", "unreported")


def misread_denials(snapshot: Mapping, mapping_cases: Iterable[Mapping], mapping_run: Mapping, cases: list[Mapping], *,
                    absent_threshold: float) -> list[dict]:
    """Every (target, expression) pair in which a truthful denial is accepted as a symptom of the target.

    ``cases`` supplies the targets: the present symptoms, worded as labels, come
    from its cases without an absent symptom.
    """
    symptoms = {d["uri"]: set(d["symptoms"]) for d in snapshot["diseases"]}
    base: dict[tuple, Mapping] = {}
    for case in cases:
        if case["wording"] == "exact" and case["absent_variant"] == "none":
            base[case["target_uri"], next(iter(case["dropped"]), None)] = case
    targets = sorted({uri for uri, _ in base})
    denials = []
    for expression in mapping_cases:
        if expression["expected_action"] != "map":
            continue
        best = mapping_run["matches"][expression["id"]][0]["candidates"][0]
        true, read = expression["expected_uri"], best["uri"]
        if best["similarity"] < absent_threshold or read == true:
            continue
        for uri in targets:
            if read not in symptoms[uri] or true in symptoms[uri]:
                continue
            for variant, dropped in (("reported", None), ("unreported", read)):
                case = base[uri, dropped]
                denials.append({**case, "id": f"denial-{variant}-{case['id']}-{expression['id']}",
                                "absent_variant": f"misread_{variant}", "weight": 1.0, "denial": variant,
                                "absent": [{"uri": true, "text": expression["input_text"],
                                            "mapping_case": expression["id"], "mapping_group": expression["group"]}]})
    return denials


def denial_summary(snapshot: Mapping, mapping_cases: list[Mapping], mapping_run: Mapping, config: Mapping,
                   policy: Mapping, cases: list[Mapping], *, absent_thresholds: Iterable[float],
                   limits: Mapping[str, Mapping]) -> list[dict]:
    """For each acceptance threshold, variant and named set of limits: how many wrong leaders are marked Reliable.

    Limits that a set does not give keep the value of the policy.
    """
    rows = []
    for threshold in absent_thresholds:
        denials = misread_denials(snapshot, mapping_cases, mapping_run, cases, absent_threshold=threshold)
        used = {**config, "mapping_thresholds": {**config["mapping_thresholds"], "absent": threshold}}
        for name, values in limits.items():
            evaluator = Evaluator(snapshot, mapping_run, used, with_limits(policy, values))
            for variant in VARIANTS:
                group = [c for c in denials if c["denial"] == variant]
                wrong = single_leader([evaluator.evaluate(c) for c in group])
                rows.append({
                    "absent_threshold": threshold, "variant": variant, "limits": name, "cases": len(group),
                    "expressions": len({c["absent"][0]["mapping_case"] for c in group}),
                    "wrong_leaders": len(wrong),
                    "flagged": {check: sum(r["checks"][check] == "flagged" for r in wrong)
                                for check in ("mapping_confidence", "polarity_conflicts", "exclusions")},
                    "reliable": sum(r["status"] == "reliable" for r in wrong),
                })
    return rows
