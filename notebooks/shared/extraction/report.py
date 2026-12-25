"""Present the extracted symptoms using the shared notebook report theme (pipeline notebook 01)."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ..presentation import render_report

Record = Mapping[str, Any]


def _column(key: str, label: str, **options: Any) -> dict:
    return {"key": key, "label": label, **options}


def _report(stage: str, title: str, **parts: Any) -> str:
    return render_report(eyebrow=f"NeSy-X · Pipeline 01 · {stage}", title=title, tables=parts.pop("tables", []), **parts)


def configuration_html(model: Record, prompt: str, options: Record) -> str:
    """The exact model version and the settings of the request."""
    return _report("Configuration", "Which model reads the text?", cards=[
        {"label": "Model", "value": model["name"], "tone": "selected"},
        {"label": "Instructions", "value": prompt},
    ], tables=[{"title": "Model version and settings", "collapsed": True, "rows": [
        {"field": "Parameters", "value": model["parameters"] or "—"},
        {"field": "Quantization", "value": model["quantization"] or "—"},
        {"field": "Digest", "value": model["digest"]},
        {"field": "Ollama version", "value": model["ollama_version"]},
        *({"field": name, "value": str(value)} for name, value in options.items()),
    ], "columns": [_column("field", "Setting"), _column("value", "Value")]}], notes=[])


def symptoms_html(text: str, extracted: Record) -> str:
    """The patient's text next to the symptoms read from it."""
    rows = [{"polarity": label, "symptom": symptom} for label, key in (("Present", "present"), ("Absent", "absent"))
            for symptom in extracted[key]]
    return _report("Extraction", "Which symptoms does the patient report and deny?", subtitle=text, cards=[
        {"label": "Present", "value": len(extracted["present"]), "format": "integer", "tone": "selected"},
        {"label": "Absent", "value": len(extracted["absent"]), "format": "integer"},
        {"label": "Seconds", "value": extracted["seconds"], "format": "decimal", "precision": 1},
    ], tables=[{"title": "Extracted symptoms", "rows": rows, "columns": [
        _column("polarity", "Polarity", nowrap=True), _column("symptom", "Symptom")]}], notes=[])


def export_html(document: Record, path: Path) -> str:
    """Describe the saved symptoms after a successful write."""
    return _report("Export", "Which artifact was saved?", tables=[
        {"title": "Saved file", "rows": [{"file": path.name, "path": str(path),
                                          "purpose": "The text, its present and absent symptoms, the model and the settings"}],
         "columns": [_column("file", "File"), _column("purpose", "Purpose"), _column("path", "Saved location")]},
        {"title": "Identity", "collapsed": True, "rows": [
            {"field": "Case identifier", "value": document["case_id"]},
            {"field": "Instructions SHA-256", "value": document["prompt_sha256"]}],
         "columns": [_column("field", "Recorded item"), _column("value", "Value")]},
    ], notes=[])
