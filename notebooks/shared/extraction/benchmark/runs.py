"""Running one model on all cases of a part, and the saved run documents."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime, timezone
from pathlib import Path

from ... import ollama
from ...files import export_id, read_json, write_json
from ..extractor import OPTIONS, extract_symptoms, prompt_sha256

SCHEMA_VERSION = "symptom-extraction-run-v2"
RUN_FILE = "run.json"


def run_model(model: str, cases: list[dict], *, part: str, cases_sha256: str, prompt: str,
              progress: Callable[[int, int], None] = lambda done, total: None) -> dict:
    """Ask the model about every case and return the run document.

    ``prompt`` is the version of the instructions, one of ``extraction.PROMPTS``.

    The model is loaded before the first case, so loading does not count towards
    the time per case, and it is unloaded at the end. An unusable answer counts as
    an empty one. Connection and Ollama errors stop the run.
    """
    description = ollama.describe(model)
    try:
        extract_symptoms("Hello.", description, prompt=prompt)
        share, answers = ollama.gpu_share(model), []
        for done, case in enumerate(cases, 1):
            answers.append({"id": case["id"], **extract_symptoms(case["text"], description, prompt=prompt)})
            progress(done, len(cases))
    finally:
        ollama.unload(model)
    return {
        "schema_version": SCHEMA_VERSION, "run_id": export_id(),
        "created_at": datetime.now(timezone.utc).isoformat(), "part": part,
        "model": description, "options": OPTIONS, "gpu_share": share,
        "prompt": prompt, "prompt_sha256": prompt_sha256(prompt), "cases_sha256": cases_sha256,
        "answers": answers,
    }


def save_run(results_dir: str | Path, run: Mapping) -> Path:
    """Write the run to ``<part>/<model>/<run_id>/run.json``; an earlier run is never overwritten."""
    path = (Path(results_dir) / run["part"] / run["model"]["name"].replace(":", "-").replace("/", "-")
            / run["run_id"] / RUN_FILE)
    if path.exists():
        raise FileExistsError(f"{path} already exists.")
    write_json(path, run)
    return path


def latest_runs(results_dir: str | Path, part: str, *, cases_sha256: str, prompt: str) -> list[dict]:
    """Return the newest run of every model that used these cases and the current text of this prompt."""
    newest: dict[str, dict] = {}
    for path in (Path(results_dir) / part).glob(f"*/*/{RUN_FILE}"):
        run = read_json(path)
        if run["cases_sha256"] != cases_sha256 or run["prompt_sha256"] != prompt_sha256(prompt):
            continue
        name = run["model"]["name"]
        if name not in newest or run["created_at"] > newest[name]["created_at"]:
            newest[name] = run
    return [newest[name] for name in sorted(newest)]
