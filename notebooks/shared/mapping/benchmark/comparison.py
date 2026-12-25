"""Compare saved mapping runs under a common recorded selection protocol.

This module validates provenance, reads thresholds selected in notebook 02,
and rescores the same test examples. It never searches for a new threshold.
Candidate and confidence-ordering diagnostics use common eligible cases.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path

from ...files import json_hash, read_json, sha256_bytes
from .inputs import validate_threshold
from .metrics import score_predictions
from .protocol import GROUPS, LLM_GROUP, PROTOCOL, SCORED
from .runs import predictions_from_result
from .selective import CONSTRAINT_ID, CRITERION_ID, risk_coverage
from .thresholds import validate_split


def _directory_id(value: str) -> str:
    """Require a portable directory identifier, never an absolute path."""
    if (not isinstance(value, str) or not value or value.strip() != value
            or value in {".", ".."} or any(c in value for c in '/\\:*?"<>|\0')):
        raise ValueError("Analysis ID must be a single non-empty directory name.")
    return value


def load_policy_analysis(source_path, source, split, cases, *, analysis_id=None):
    """Load and validate one source-linked multi-policy export.

    Automatic selection uses the latest sorted export-directory ID. An explicit
    ID pins an export within the source run. Missing automatic exports return
    ``None``; missing pinned exports raise. Incompatible exports always raise;
    older or legacy-format analyses are never substituted silently.
    """
    source_path = Path(source_path)
    directory = source_path.parent / "threshold-policies"
    if analysis_id is not None:
        path = directory / _directory_id(analysis_id) / "threshold-policies.json"
    else:
        paths = sorted(directory.glob("*/threshold-policies.json"))
        if not paths:
            return None
        path = paths[-1]
    analysis = read_json(path)
    if (analysis.get("schema_version") != "1.0"
            or analysis.get("analysis_id") != "semantic-mapping-threshold-policies-v1"):
        raise ValueError(f"Unsupported threshold-policy analysis: {path}")
    expected = {
        "source_run_id": source["run_id"], "config_name": source["config_name"],
        "source_run_sha256": sha256_bytes(source_path.read_bytes()),
        "test_file_sha256": source["test_file_sha256"],
        "ontology_file_sha256": source["ontology_file_sha256"],
        "split_sha256": json_hash(split),
    }
    for key, value in expected.items():
        if analysis.get(key) != value:
            raise ValueError(f"Threshold analysis {key} does not match the source run or split: {path}")
    selection = analysis["selection"]
    dev_ids = [c["id"] for c in cases if split["assignments"][c["id"]] == "development"]
    if (selection.get("partition") != "development"
            or selection.get("groups") != list(GROUPS[1:])
            or selection.get("group_weight") != 0.25
            or selection.get("criterion_id") != CRITERION_ID
            or selection.get("development_case_ids_sha256") != json_hash(dev_ids)):
        raise ValueError("Threshold analysis does not use the expected development selection protocol.")
    names = [p["name"] for p in analysis["policies"]]
    if len(names) != len(set(names)):
        raise ValueError("Threshold analysis contains duplicate policy names.")
    return path, analysis


def _selected_policy(analysis, name):
    """Resolve a requested policy while preserving absent/infeasible states."""
    resolved = "legacy" if name == "cost_sensitive_primary" and analysis["parameters"]["primary_cost"] == 0 else name
    found = [p for p in analysis["policies"] if p["name"] == resolved]
    if not found:
        return None
    policy = found[0]
    if policy["status"] not in {"selected", "infeasible"}:
        raise ValueError("Unknown saved threshold-policy status.")
    if name == "empirical_constraints":
        if policy["criterion_id"] != CONSTRAINT_ID:
            raise ValueError("Constrained policy has an unexpected selection criterion.")
        for key in ("precision_target", "max_no_match_false_acceptance", "min_accepted_per_mapping_group"):
            if policy.get(key) != analysis["parameters"][key]:
                raise ValueError("Constrained policy disagrees with its recorded parameters.")
    else:
        if policy["criterion_id"] != CRITERION_ID or policy["status"] != "selected":
            raise ValueError("Cost-sensitive policy has an unexpected criterion or status.")
        expected_cost = (analysis["parameters"]["primary_cost"] if name == "cost_sensitive_primary"
                         else 0.0 if name == "legacy" else float(name.removeprefix("cost_sensitive_c_")))
        if policy.get("cost") != expected_cost:
            raise ValueError("Selected policy cost disagrees with its name or primary assumption.")
    if policy["status"] == "infeasible":
        if policy.get("threshold") is not None:
            raise ValueError("An infeasible policy must not contain an applied threshold.")
    else:
        validate_threshold(policy["threshold"])
    return policy


def _policy_label(name, parameters):
    if name == "empirical_constraints":
        return "Empirical constraints"
    if name == "legacy":
        return "Legacy (c=0)"
    if name == "cost_sensitive_primary":
        return (f"Primary cost-sensitive (c={parameters['primary_cost']:g})" if parameters
                else "Primary cost-sensitive")
    return f"Cost-sensitive (c={float(name.removeprefix('cost_sensitive_c_')):g})"


def _ranking_diagnostics(cases, predictions_by_name, catalogue_count):
    """Use identical eligible test case IDs across configurations and signals."""
    retrieval = []
    common_candidate_ids = {}
    for k in (1, 3, 5):
        effective = min(k, catalogue_count)
        eligible = [i for i, c in enumerate(cases) if c["expected_action"] == "map"
                    and all(effective == 1 or len(p[i].get("candidates", [])) >= effective
                            for p in predictions_by_name.values())]
        common_candidate_ids[str(k)] = [cases[i]["id"] for i in eligible]
        for group in GROUPS[1:-1]:
            indices = [i for i in eligible if cases[i]["group"] == group]
            total = sum(c["group"] == group for c in cases)
            for name, predictions in predictions_by_name.items():
                def hit(i):
                    if effective == 1:
                        return predictions[i]["mapped_uri"] == cases[i]["expected_uri"]
                    return any(p["uri"] == cases[i]["expected_uri"] for p in predictions[i]["candidates"][:effective])
                hits = sum(hit(i) for i in indices)
                available = sum(c["group"] == group and (effective == 1 or len(p.get("candidates", [])) >= effective)
                                for c, p in zip(cases, predictions, strict=True))
                retrieval.append({
                    "configuration": name, "group": group, "k": k, "effective_k": effective,
                    "total_cases": total, "available_cases": available, "evaluated_cases": len(indices),
                    "excluded_from_common_cases": total - len(indices), "correct_in_top_k": hits,
                    "recall_at_k": hits / len(indices) if indices else None,
                    "case_ids_sha256": json_hash([cases[i]["id"] for i in indices]),
                })

    paired = [i for i in range(len(cases)) if all(p[i].get("mapping_margin") is not None
                                                for p in predictions_by_name.values())]
    paired_cases = [cases[i] for i in paired]
    aurc_rows = []
    for name, predictions in predictions_by_name.items():
        for signal in ("similarity", "mapping_margin"):
            for row in risk_coverage(paired_cases, [predictions[i] for i in paired], signal=signal):
                group = row["group"]
                includes = lambda c: group == "ALL_NON_EXACT" or c["group"] == group
                total = sum(includes(c) for c in cases)
                aurc_rows.append({
                    "configuration": name, "group": group, "signal": signal, "aurc": row["aurc"],
                    "total_cases": total, "eligible_cases": row["eligible_cases"],
                    "available_cases": sum(includes(c) and p.get("mapping_margin") is not None
                                           for c, p in zip(cases, predictions, strict=True)),
                    "excluded_from_common_cases": total - row["eligible_cases"],
                    "case_ids_sha256": json_hash([c["id"] for c in paired_cases if includes(c)]),
                })
    return retrieval, aurc_rows, {
        "recall_at_k": common_candidate_ids,
        "paired_aurc": [cases[i]["id"] for i in paired],
    }


def build_comparison(runs, cases, identities, split, *, policy_name="cost_sensitive_primary", analysis_ids=None):
    """Rescore one recorded policy per configuration on the shared test split.

    All available analysis exports must have identical selection assumptions,
    including costs, constraints, group weighting, ties and development IDs.
    No threshold is selected here. Missing analyses/policies and infeasible
    constraints remain explicit; fixed results remain available without them.
    An explicit ``analysis_ids`` mapping pins exports by configuration name.
    """
    if not runs:
        raise ValueError("No saved runs selected. Run notebook 01 first.")
    allowed = {"cost_sensitive_primary", "legacy", "empirical_constraints"}
    if policy_name not in allowed:
        if not isinstance(policy_name, str) or not policy_name.startswith("cost_sensitive_c_"):
            raise ValueError("Unsupported comparison policy name.")
        try:
            cost = float(policy_name.removeprefix("cost_sensitive_c_"))
        except ValueError as exc:
            raise ValueError("Invalid cost-sensitive policy name.") from exc
        if not 0 < cost < float("inf"):
            raise ValueError("Sensitivity policy cost must be positive and finite.")
    validate_split(split, cases, identities["test_file_sha256"])
    names = [result["config_name"] for _, result in runs]
    if len(names) != len(set(names)):
        raise ValueError("Select one saved run per configuration.")
    analysis_ids = {} if analysis_ids is None else analysis_ids
    if not isinstance(analysis_ids, Mapping) or set(analysis_ids) - set(names):
        raise ValueError("Analysis IDs must refer only to selected configurations.")
    fixed_rows, fixed_test_rows, selected_rows, llm_rows, configurations = [], [], [], [], []
    missing, missing_policy, infeasible = [], [], []
    signature, parameters = None, None
    predictions_by_name = {}
    test_indices = [i for i, c in enumerate(cases) if split["assignments"][c["id"]] == "test"]
    test_cases = [cases[i] for i in test_indices]
    llm_indices = [i for i, c in enumerate(cases) if c["group"] == LLM_GROUP]
    if not test_cases or any(c["annotation_status"] not in SCORED or c["group"] == "EXACT" for c in test_cases):
        raise ValueError("Comparison requires scored non-EXACT test examples.")
    catalogue_count = len(read_json(identities["ontology_file"]))

    for path, result in runs:
        path = Path(path)
        if json_hash(read_json(path)) != json_hash(result):
            raise ValueError("In-memory source run disagrees with its saved file.")
        predictions = predictions_from_result(result, cases, identities)
        test_predictions = [predictions[i] for i in test_indices]
        name = result["config_name"]
        predictions_by_name[name] = test_predictions

        def score_llm(threshold, policy):
            """Add the LLM expressions of this configuration, scored at one threshold."""
            if llm_indices:
                stats = score_predictions([cases[i] for i in llm_indices], [predictions[i] for i in llm_indices],
                                          threshold)["summary"][LLM_GROUP]
                llm_rows.append({"configuration": name, "run_id": result["run_id"], "policy": policy,
                                 "threshold": threshold, "group": LLM_GROUP, **stats})

        score_llm(result["threshold"], "fixed")
        for destination, eval_cases, eval_predictions, groups in (
            (fixed_rows, cases, predictions, GROUPS),
            (fixed_test_rows, test_cases, test_predictions, GROUPS[1:]),
        ):
            summary = score_predictions(eval_cases, eval_predictions, result["threshold"])["summary"]
            destination.extend({"configuration": name, "run_id": result["run_id"],
                                "threshold": result["threshold"], "group": group, **summary[group]}
                               for group in groups)
        provenance = {
            "configuration": name, "model": result["model"], "model_revision": result["model_revision"],
            "run_id": result["run_id"], "source_run_path": str(path.resolve()),
            "source_run_sha256": sha256_bytes(path.read_bytes()),
            "fixed_threshold": result["threshold"], "selected_threshold": None,
            "threshold_analysis": None, "threshold_analysis_sha256": None,
            "policy_name": policy_name, "policy_status": "missing_analysis", "policy_reason": None,
            "criterion_id": None, "cost": None,
        }
        configurations.append(provenance)
        loaded = load_policy_analysis(path, result, split, cases, analysis_id=analysis_ids.get(name))
        if loaded is None:
            missing.append(name)
            continue
        analysis_path, analysis = loaded
        current_signature = {"parameters": analysis["parameters"], "selection": analysis["selection"]}
        if signature is None:
            signature, parameters = current_signature, analysis["parameters"]
        elif current_signature != signature:
            raise ValueError(f"Threshold-analysis assumptions differ for {name}. Select exports with identical costs, constraints and selection protocol.")
        provenance.update(threshold_analysis=str(analysis_path.resolve()),
                          threshold_analysis_sha256=sha256_bytes(analysis_path.read_bytes()))
        policy = _selected_policy(analysis, policy_name)
        if policy is None:
            provenance["policy_status"] = "missing_policy"
            missing_policy.append(name)
            continue
        provenance.update(policy_status=policy["status"], policy_reason=policy.get("reason"),
                          criterion_id=policy["criterion_id"], cost=policy.get("cost"))
        if policy["status"] == "infeasible":
            infeasible.append(name)
            continue
        provenance["selected_threshold"] = policy["threshold"]
        score_llm(policy["threshold"], "selected")
        summary = score_predictions(test_cases, test_predictions, policy["threshold"])["summary"]
        selected_rows.extend({"configuration": name, "run_id": result["run_id"],
                              "threshold": policy["threshold"], "group": group, **summary[group]}
                             for group in GROUPS[1:])

    retrieval, aurc, common = _ranking_diagnostics(test_cases, predictions_by_name, catalogue_count)
    return {
        "schema_version": "2.0", "protocol_id": PROTOCOL,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "test_file_sha256": identities["test_file_sha256"],
        "ontology_file_sha256": identities["ontology_file_sha256"], "split_sha256": json_hash(split),
        "source_runs": [str(Path(path).resolve()) for path, _ in runs], "configurations": configurations,
        "evaluation_status": split["status"], "test_case_ids": [c["id"] for c in test_cases],
        "selected_policy": {"name": policy_name, "label": _policy_label(policy_name, parameters),
                            "selection_signature": signature},
        "fixed_threshold_test_partition": fixed_test_rows, "fixed_threshold_full_dataset": fixed_rows,
        "development_selected_threshold_test_partition": selected_rows,
        **({"llm_expressions": llm_rows} if llm_rows else {}),
        "configurations_missing_threshold_analysis": missing,
        "configurations_missing_policy": missing_policy, "configurations_infeasible_policy": infeasible,
        "retrieval_test_partition": retrieval, "aurc_test_partition": aurc,
        "diagnostic_common_case_ids": common,
        "aurc_definition": "right-endpoint step sum over complete equal-score blocks; same paired test cases across configurations and signals",
        "note": split["note"],
    }
