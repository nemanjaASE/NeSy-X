"""Running one model on all cases of a part, exactly as pipeline notebook 05 does, and the saved run documents."""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping
from datetime import datetime, timezone
from pathlib import Path

from ... import ollama
from ...files import export_id, read_json, write_json
from ..client import connect
from ..generation import PROMPT_VERSION, prompt_sha256, write_explanation

SCHEMA_VERSION = "explanation-run-v1"
RUN_FILE = "run.json"


def run_model(model: str, cases: list[dict], *, part: str, cases_sha256: str,
              progress: Callable[[int, int], None] = lambda done, total: None) -> dict:
    """Let the model explain every case and return the run document.

    Every answer is kept, also those that were returned to the model for correction,
    so a change in scoring does not require another run. The model is loaded before
    the first case and unloaded at the end. Connection and Ollama errors stop the run.
    """
    description, complete = ollama.describe(model), connect("local", model)
    answers: list[str] = []

    def record(messages: list[dict]) -> str:
        answers.append(complete(messages))
        return answers[-1]

    texts = []
    try:
        complete([{"role": "user", "content": "Return an empty JSON object."}])
        share = ollama.gpu_share(model)
        for done, case in enumerate(cases, 1):
            answers.clear()
            started = time.perf_counter()
            written = write_explanation(record, case["brief"], case["vocabulary"])
            texts.append({"id": case["id"], "answers": list(answers), "text": written["text"],
                          "problems": written["problems"], "seconds": time.perf_counter() - started})
            progress(done, len(cases))
    finally:
        ollama.unload(model)
    return {
        "schema_version": SCHEMA_VERSION, "run_id": export_id(),
        "created_at": datetime.now(timezone.utc).isoformat(), "part": part, "model": description, "gpu_share": share,
        "prompt_version": PROMPT_VERSION, "prompt_sha256": prompt_sha256(), "cases_sha256": cases_sha256,
        "texts": texts,
    }


def save_run(results_dir: str | Path, run: Mapping) -> Path:
    """Write the run to ``<part>/<model>/<run_id>/run.json``; an earlier run is never overwritten."""
    path = (Path(results_dir) / run["part"] / run["model"]["name"].replace(":", "-").replace("/", "-")
            / run["run_id"] / RUN_FILE)
    if path.exists():
        raise FileExistsError(f"{path} already exists.")
    write_json(path, run)
    return path


def latest_runs(results_dir: str | Path, part: str, *, cases_sha256: str) -> list[dict]:
    """Return the newest run of every model that used these cases and the current prompt."""
    newest: dict[str, dict] = {}
    for path in (Path(results_dir) / part).glob(f"*/*/{RUN_FILE}"):
        run = read_json(path)
        if run["cases_sha256"] != cases_sha256 or run["prompt_sha256"] != prompt_sha256():
            continue
        name = run["model"]["name"]
        if name not in newest or run["created_at"] > newest[name]["created_at"]:
            newest[name] = run
    return [newest[name] for name in sorted(newest)]
