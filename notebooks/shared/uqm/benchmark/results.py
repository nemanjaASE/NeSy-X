"""The saved result document of one UQM benchmark run."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path

from ...files import export_id, fingerprint_sources, write_json
from .summary import summarise

SCHEMA_VERSION = "uqm-benchmark-results-v2"
RESULTS_FILE = "uqm-benchmark-results.json"
REPORT_FILE = "results.md"
IMPLEMENTATION_FILES = (
    "files.py", "inference/scoring.py",
    "uqm/policy.json", "uqm/policy.py", "uqm/documents.py", "uqm/reasons.py", "uqm/context.py",
    "uqm/sensitivity.py", "uqm/checks.py", "uqm/follow_up.py", "uqm/assessment.py",
    "uqm/benchmark/cases.py", "uqm/benchmark/runner.py", "uqm/benchmark/summary.py", "uqm/benchmark/results.py",
)


def build_results(config: Mapping, cases_manifest: Mapping, mapping_run_sha256: str, policy: Mapping,
                  records: list[dict], *, split: str) -> dict:
    """Assemble the result document: provenance, summaries and one compact record per case."""
    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": export_id(), "created_at": datetime.now(timezone.utc).isoformat(),
        "split": split, "config": dict(config),
        "cases": {"dataset_version": cases_manifest["dataset_version"], "files": cases_manifest["files"],
                  "parameters": cases_manifest["parameters"]},
        "mapping_run_sha256": mapping_run_sha256,
        "policy": {"version": policy["version"], "status": policy.get("status"),
                   "thresholds": dict(policy["thresholds"])},
        "implementation_sha256": fingerprint_sources(IMPLEMENTATION_FILES),
        "summary": summarise(records),
        "records": records,
    }


def save_results(benchmark_dir: str | Path, results: Mapping) -> Path:
    """Write the results and their Markdown report to ``results/<config>/<run_id>/``; never overwrite.

    Returns the path of the JSON file.
    """
    from .report import results_markdown

    path = Path(benchmark_dir) / "results" / results["config"]["name"] / results["run_id"] / RESULTS_FILE
    if path.exists():
        raise FileExistsError(f"{path} already exists.")
    write_json(path, results)
    (path.parent / REPORT_FILE).write_text(results_markdown(results), encoding="utf-8")
    return path
