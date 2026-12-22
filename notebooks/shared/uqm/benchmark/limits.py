"""Select the UQM limits on development cases (notebook 02).

A setting is one value for each limit in :data:`LIMITS`. The two limits for absent
symptoms are not selected: in the ordinary cases a denied symptom never rules out
the target, so these cases cannot show how strict they must be. They keep the
value of the policy. The criterion is fixed before the search: among the settings whose Reliable results
are correct at least ``target`` of the time **in every wording**, take the one
that marks the most correct answers Reliable. A limit can be fixed beforehand; the
criterion then selects the others. Ties go to the setting with the
higher precision, then to the stricter one.

Only cases with a single leading disease are used, because the limits cannot
change the status of the others.
"""

from __future__ import annotations

import random
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

from ...files import export_id, fingerprint_sources, write_json
from ..assessment import assess
from ..policy import THRESHOLDS
from ..reasons import BLOCKING_SEVERITIES
from .cases import WORDINGS
from .results import IMPLEMENTATION_FILES
from .runner import Evaluator

SELECTION_SCHEMA = "uqm-limit-selection-v1"
SELECTION_FILE = "limit-selection.json"
LIMITS = tuple(name for name in THRESHOLDS if not name.startswith("absent_"))
# With these limits no limit-based check ever flags, or every one of them does.
_LOOSEST = {"borderline_acceptance": 0, "ambiguous_mapping_margin": 0, "small_relative_lead": 0,
            "few_matched_symptoms": 0}
_STRICTEST = {"borderline_acceptance": 2, "ambiguous_mapping_margin": 2, "small_relative_lead": 2,
              "few_matched_symptoms": 10_000}

Setting = tuple  # one value per limit, in the order of LIMITS


def as_limits(setting: Setting) -> dict:
    """A setting as limit names and values; the limits for absent symptoms are not part of it."""
    return dict(zip(LIMITS, setting))


def with_limits(policy: Mapping, limits: Mapping) -> dict:
    """The policy with some of its limits replaced."""
    return {**policy, "thresholds": {**policy["thresholds"], **limits}}


def case_profile(evaluator: Evaluator, case: Mapping) -> dict | None:
    """The values that decide, for any setting, whether a case is Reliable; None without a single leader.

    The UQM itself is run with the loosest and the strictest limits. The first run
    shows whether a reason that no limit controls already prevents Reliable, the
    second shows the measured value behind every reason that a limit controls. Reasons
    about absent symptoms follow the policy in both runs.
    """
    trace, inference = evaluator.documents(case)
    leaders = [d["uri"] for d in inference["included"] if d["rank_best"] == 1]
    if len(leaders) != 1:
        return None

    def blocking(limits: Mapping) -> list[dict]:
        reasons = assess(trace, inference, policy=with_limits(evaluator.policy, limits))["reasons"]
        return [r for r in reasons if r["severity"] in BLOCKING_SEVERITIES]

    lead, matched, readings = None, None, set()
    for reason in blocking(_STRICTEST):
        evidence = reason["evidence"]
        if reason["id"] == "small_lead":
            lead = evidence["relative_lead"]
        elif reason["id"] == "little_evidence":
            matched = len(evidence["matched_symptoms"])
        elif reason["id"] == "uncertain_mapping" and evidence["kind"] == "present":
            readings.add((evidence["similarity"] - evidence["applied_threshold"], evidence["mapping_margin"]))
    return {"id": case["id"], "target_uri": case["target_uri"], "wording": case["wording"], "weight": case["weight"],
            "correct": leaders[0] == case["target_uri"], "always_blocked": bool(blocking(_LOOSEST)),
            "lead": lead, "matched": matched, "readings": sorted(readings, key=str)}


def is_reliable(profile: Mapping, setting: Setting) -> bool:
    """Whether the UQM marks the case Reliable under the given limits."""
    borderline, ambiguous, small_lead, few_matched = setting
    return not (profile["always_blocked"] or profile["lead"] < small_lead or profile["matched"] < few_matched
                or any(excess < borderline or (margin is not None and margin < ambiguous)
                       for excess, margin in profile["readings"]))


def disease_folds(diseases: Iterable[Mapping], *, folds: int, seed: int) -> dict[str, int]:
    """Assign diseases to folds; diseases with identical symptom lists share a fold."""
    groups: dict[tuple, list[str]] = {}
    for disease in diseases:
        groups.setdefault(tuple(sorted(disease["symptoms"])), []).append(disease["uri"])
    ordered = sorted(groups.values())
    random.Random(seed).shuffle(ordered)
    return {uri: index % folds for index, members in enumerate(ordered) for uri in members}


class LimitSearch:
    """Outcome of every setting, kept per fold and wording so that any subset can be summed."""

    def __init__(self, profiles: list[Mapping], grid: Mapping[str, Iterable], folds: Mapping[str, int],
                 extra_settings: Iterable[Setting] = ()):
        if set(grid) != set(LIMITS):
            raise ValueError(f"The grid must give values for exactly {sorted(LIMITS)}.")
        self.settings = list(product(*(sorted(grid[name]) for name in LIMITS)))
        self.folds = sorted({folds[p["target_uri"]] for p in profiles})
        self._cells: dict[tuple, dict[tuple, list]] = {}
        for setting in dict.fromkeys([*self.settings, *extra_settings]):
            cells = {(f, w): [0.0, 0.0, 0.0, 0.0, 0, 0] for f in self.folds for w in WORDINGS}
            for profile in profiles:
                cell = cells[folds[profile["target_uri"]], profile["wording"]]
                weight, correct = profile["weight"], profile["correct"]
                cell[0] += weight
                cell[1] += weight if correct else 0.0
                cell[4] += not correct
                if is_reliable(profile, setting):
                    cell[2] += weight
                    cell[3] += weight if correct else 0.0
                    cell[5] += not correct
            self._cells[setting] = cells

    def outcome(self, setting: Setting, *, folds: Iterable[int] | None = None, wording: str | None = None) -> dict:
        """How well Reliable separates the answers under one setting."""
        return _outcome(self._parts(setting, folds, wording))

    def select(self, target: float, *, fixed: Mapping | None = None,
               folds: Iterable[int] | None = None) -> Setting | None:
        """The setting chosen by the criterion of this module, or None when no setting meets the target.

        ``fixed`` gives the value of every limit that is not selected.
        """
        fixed = fixed or {}
        folds = list(self.folds if folds is None else folds)
        best, best_key = None, None
        for setting in self.settings:
            if any(as_limits(setting)[name] != value for name, value in fixed.items()):
                continue
            precisions = [self.outcome(setting, folds=folds, wording=w)["correct_when_reliable"] for w in WORDINGS]
            if any(p is None or p < target for p in precisions):
                continue
            overall = self.outcome(setting, folds=folds)
            key = (round(overall["correct_kept_reliable"], 12), round(overall["correct_when_reliable"], 12), setting)
            if best_key is None or key > best_key:
                best, best_key = setting, key
        return best

    def cross_validate(self, target: float, *, fixed: Mapping | None = None) -> dict:
        """Select on all folds but one, measure on the one left out, and sum over the folds.

        This shows what the selection procedure achieves on diseases it has not seen.
        """
        chosen, parts = [], {w: [] for w in WORDINGS}
        for held_out in self.folds:
            setting = self.select(target, fixed=fixed, folds=[f for f in self.folds if f != held_out])
            chosen.append({"fold": held_out, "limits": as_limits(setting) if setting else None})
            if setting:
                for wording in WORDINGS:
                    parts[wording] += self._parts(setting, [held_out], wording)
        return {"folds": chosen, "overall": _outcome([p for w in WORDINGS for p in parts[w]]),
                "wordings": {w: _outcome(parts[w]) for w in WORDINGS}}

    def _parts(self, setting: Setting, folds: Iterable[int] | None, wording: str | None) -> list[list]:
        return [self._cells[setting][f, w] for f in (self.folds if folds is None else folds)
                for w in WORDINGS if wording in (None, w)]


def _outcome(parts: list[list]) -> dict:
    total, correct, reliable, kept, incorrect, accepted = [sum(column) for column in zip(*parts)] or [0] * 6
    return {
        "correct": correct / total if total else None,
        "reliable_share": reliable / total if total else None,
        "correct_when_reliable": kept / reliable if reliable else None,
        "correct_kept_reliable": kept / correct if correct else None,
        "incorrect_cases": incorrect, "incorrect_reliable_cases": accepted,
    }


def selection_summary(search: LimitSearch, *, target: float, current: Setting, targets: Iterable[float],
                      fixed: Mapping | None = None) -> dict:
    """Everything shown by notebook 02: the selected setting, the alternatives and the cross-validation."""
    fixed = dict(fixed or {})
    selected = search.select(target, fixed=fixed)
    if selected is None:
        raise ValueError(f"No allowed setting is correct at least {target:.1%} of the time in every wording.")

    def row(setting: Setting) -> dict:
        return {"limits": as_limits(setting), **search.outcome(setting),
                "wordings": {w: search.outcome(setting, wording=w) for w in WORDINGS}}

    alternatives = []
    for level in targets:
        setting = search.select(level, fixed=fixed)
        alternatives.append({"target": level, "result": row(setting) if setting else None})
    sensitivity = []
    for index, name in enumerate(LIMITS):
        for value in sorted({setting[index] for setting in search.settings}):
            setting = (*selected[:index], value, *selected[index + 1:])
            sensitivity.append({"limit": name, "value": value, "selected": value == selected[index], **row(setting)})
    unrestricted = search.select(target)
    return {"target": target, "settings": len(search.settings), "fixed": fixed,
            "unrestricted": row(unrestricted), "current": row(current), "selected": row(selected),
            "alternatives": alternatives, "sensitivity": sensitivity, "cross_validation": search.cross_validate(target, fixed=fixed)}


def build_selection(config: Mapping, cases_manifest: Mapping, mapping_run_sha256: str, policy: Mapping,
                    parameters: Mapping, summary: Mapping) -> dict:
    """The saved document: provenance, search parameters and the summary."""
    return {
        "schema_version": SELECTION_SCHEMA, "run_id": export_id(),
        "created_at": datetime.now(timezone.utc).isoformat(), "split": "development", "config": dict(config),
        "cases": {"dataset_version": cases_manifest["dataset_version"], "files": cases_manifest["files"]},
        "mapping_run_sha256": mapping_run_sha256,
        "policy": {"version": policy["version"], "thresholds": dict(policy["thresholds"])},
        "parameters": dict(parameters),
        "implementation_sha256": fingerprint_sources([*IMPLEMENTATION_FILES, "uqm/benchmark/limits.py", "uqm/benchmark/denials.py"]),
        "summary": summary,
    }


def save_selection(benchmark_dir: str | Path, selection: Mapping) -> Path:
    """Write the selection to ``limit-selection/<config>/<run_id>/`` with a Markdown report; never overwrite."""
    from .report import selection_markdown

    folder = Path(benchmark_dir) / "limit-selection" / selection["config"]["name"] / selection["run_id"]
    folder.mkdir(parents=True, exist_ok=False)
    write_json(folder / SELECTION_FILE, selection)
    (folder / "results.md").write_text(selection_markdown(selection), encoding="utf-8")
    return folder / SELECTION_FILE
