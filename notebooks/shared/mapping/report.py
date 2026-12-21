"""Present semantic-mapping stages using the shared notebook report theme.

These adapters consume the pipeline's prepared records and metadata. They
return escaped HTML without changing decisions, modifying inputs, accessing
Neo4j, loading encoders, or writing artifacts. Counts describe this case;
they are not benchmark estimates of accuracy or clinical confidence.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from ..presentation import CardSpec, ColumnSpec, TableSpec, render_report

Record = Mapping[str, Any]


def _json(value: Any) -> str:
    """Format structured metadata without dropping false, zero, or null values."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def _column(key: str, label: str, **options: Any) -> ColumnSpec:
    return {"key": key, "label": label, **options}


def _fields(title: str, values: Sequence[tuple[str, Any]], *, collapsed: bool = False) -> TableSpec:
    """Declare a readable metadata table; rendering and escaping remain shared."""
    return {
        "title": title,
        "rows": [{"field": key, "value": value} for key, value in values],
        "columns": [_column("field", "Recorded item"), _column("value", "Value")],
        "collapsed": collapsed,
    }


def _report(stage: str, title: str, *, tables: Sequence[TableSpec],
            cards: Sequence[CardSpec] = (), notes: Sequence[str] = (),
            subtitle: str = "") -> str:
    return render_report(
        eyebrow=f"NeSy-X · Pipeline 02 · {stage}", title=title,
        subtitle=subtitle, tables=tables, cards=cards, notes=notes,
    )


def configuration_html(*, model_name: str, revision: str | None, encoding: Record,
                       policy: Record, top_k: int, notebooks_dir: Path,
                       results_dir: Path) -> str:
    """Show configured policy and paths before any catalogue or model is loaded."""
    return _report("Configuration", "Which settings govern this mapping run?", cards=[
        {"label": "Candidate limit per finding", "value": top_k, "format": "integer"},
        {"label": "Threshold source", "value": policy["source"]["kind"]},
    ], tables=[
        _fields("Encoder and decision rule", [
            ("Input model", model_name),
            ("Requested repository revision", revision or "Unpinned (None)"),
            ("Explicit encoding arguments", _json(encoding)),
            ("Acceptance score", policy["score"]),
            ("Acceptance operator", policy["operator"]),
            ("Threshold relationship", policy["polarity_mode"]),
        ]),
        {"title": "Threshold applied to each reported polarity", "rows": [
            {"polarity": kind, "threshold": policy["thresholds"][kind]}
            for kind in ("present", "absent")
        ], "columns": [_column("polarity", "Reported polarity"),
                       _column("threshold", "Acceptance threshold", format="threshold")]},
        _fields("Project paths", [("Notebook root", notebooks_dir),
                                  ("Output directory", results_dir)], collapsed=True),
    ], notes=[
        "An empty encoding dictionary preserves library/model defaults. It does not explicitly add a query or passage prefix.",
        "A manual reference threshold is a configured cutoff; it is not a probability or a benchmark-selected operating point.",
    ])


def case_input_html(symptom_input: Record) -> str:
    """Show supplied expressions in order, including duplicates before preparation."""
    rows = [
        {"polarity": kind, "expression": expression}
        for kind in ("present", "absent") for expression in symptom_input[kind]
    ]
    return _report("Case input", "Which expressions were supplied?", tables=[{
        "title": "Original case input", "rows": rows,
        "columns": [_column("polarity", "Reported polarity"), _column("expression", "Input expression")],
        "sample_size": len(rows),
    }], notes=["Absent means explicitly reported as absent. Unmentioned symptoms are not added to either list."])


def prepared_findings_html(original: Record, findings: Sequence[Record]) -> str:
    """Distinguish supplied expressions from the findings retained for mapping."""
    original_count = sum(len(original[kind]) for kind in ("present", "absent"))
    return _report("Preparation", "Which findings will be mapped?", cards=[
        {"label": "Supplied expressions", "value": original_count, "format": "integer"},
        {"label": "Prepared findings", "value": len(findings), "format": "integer"},
        {"label": "Lexical duplicates removed", "value": original_count - len(findings), "format": "integer"},
    ], tables=[{
        "title": "Prepared findings", "rows": [
            {"number": i, "polarity": row["kind"], "expression": row["input_symptom"]}
            for i, row in enumerate(findings, 1)
        ], "columns": [_column("number", "Finding", format="integer"),
                       _column("polarity", "Reported polarity"), _column("expression", "Retained expression")],
    }], notes=[
        "Lexical deduplication compares case and whitespace within each polarity. The first original expression is retained.",
        "Different expressions remain separate findings even if they later map to the same concept.",
    ])


def ontology_html(info: Record, ontology_rows: Sequence[Record], *, preview_count: int = 5) -> str:
    """Summarize the validated catalogue without displaying its embedding matrix."""
    if type(preview_count) is not int or preview_count < 1:
        raise ValueError("preview_count must be a positive integer.")
    cards = [{"label": "Candidate concepts", "value": info["concept_count"], "format": "integer"}]
    candidate_filter = info.get("source", {}).get("candidate_filter")
    if candidate_filter:
        cards.append({"label": f"Excluded ({candidate_filter['excluded']})",
                      "value": candidate_filter["excluded_count"], "format": "integer"})
    cards += [
        {"label": "Embedding dimensions", "value": info["embedding_dimension"], "format": "integer"},
        {"label": "Stored-vector provenance", "value": info["embedding_provenance"]["status"]},
    ]
    return _report("Ontology catalogue", "Which concepts and vectors are available?", cards=cards, tables=[{
        "title": "Catalogue preview", "rows": ontology_rows[:preview_count],
        "description": f"First {min(preview_count, len(ontology_rows))} concepts in loaded order; this is not a similarity ranking.",
        "columns": [_column("label", "Ontology label"), _column("uri", "Concept URI")],
    }, _fields("Catalogue and vector fingerprints", [
        ("Catalogue SHA-256 (URI/label pairs)", info["catalogue_sha256"]),
        ("Index SHA-256 (ordered records and vectors)", info["index_sha256"]),
        ("Catalogue hash format", info["catalogue_hash_format"]),
        ("Index hash format", info["index_hash_format"]),
        ("Catalogue source", _json(info.get("source", {}))),
    ], collapsed=True)], notes=[
        "The catalogue passed structural validation. Stored-vector origin and compatibility with the input encoder remain unverified.",
        "Fingerprints identify the loaded data; they do not archive the ontology or prove semantic correctness.",
    ])


def encoder_html(encoder: Record) -> str:
    """Present observed encoder metadata, keeping missing provenance explicit."""
    prompt = encoder["effective_prompt"]
    prompt_display = "No active text prefix" if prompt == "" else _json(prompt) if prompt is not None else None
    return _report("Input encoder", "How will input expressions be encoded?", cards=[
        {"label": "Initialization status", "value": encoder["status"]},
        {"label": "Maximum sequence length (tokens)", "value": encoder["max_seq_length"], "format": "integer"},
    ], tables=[_fields("Encoder identity and text preparation", [
        ("Model", encoder["model_name"]),
        ("Requested repository revision", encoder["requested_revision"] or "Unpinned (None)"),
        ("Observed backbone commit", encoder["backbone_commit"]),
        ("Explicit encoding arguments", _json(encoder["encoding_arguments"])),
        ("Effective text prompt", prompt_display),
        ("Prompt source", encoder.get("prompt_source")),
        ("Catalogue compatibility", encoder["catalogue_compatibility"]),
    ]), {
        "title": "Encoder modules and pooling", "collapsed": True,
        "rows": [{"number": i, "module": module["type"],
                  "configuration": _json(module["configuration"]) if "configuration" in module else None}
                 for i, module in enumerate(encoder["modules"], 1)],
        "columns": [_column("number", "Position", format="integer"),
                    _column("module", "Module type"), _column("configuration", "Exposed pooling configuration")],
    }, _fields("Runtime package versions", list(encoder["runtime_packages"].items()), collapsed=True)], notes=[
        "An em dash means that a value is unavailable or not applicable. The encoder is not loaded for an empty case.",
        "An observed backbone commit does not replace a pinned revision of the complete model repository.",
    ])


def candidates_html(matches: Sequence[Record]) -> str:
    """Display recorded top-1 decisions and expandable alternatives per finding.

    Similarities and margins remain scores, never percentages. Highlighting
    denotes the first rank only. Rounded display values do not drive decisions.
    """
    rows = []
    alternatives: list[TableSpec] = []
    for i, match in enumerate(matches, 1):
        rows.append({
            "number": i, "expression": match["input_symptom"], "polarity": match["kind"],
            "label": match["mapped_symptom"], "similarity": match["similarity"],
            "threshold": match["applied_threshold"], "margin": match["mapping_margin"],
            "decision": [{"label": match["decision"], "tone": "reference" if match["is_match"] else "neutral"}],
        })
        alternatives.append({
            "title": f"Finding {i}: {match['input_symptom']} ({match['kind']}) — ranked candidates",
            "description": "Rank 1 is highlighted. Only its score determines acceptance; the other rows are retained alternatives.",
            "collapsed": True, "highlight_key": "first",
            "rows": [{**candidate, "first": candidate["rank"] == 1} for candidate in match["candidates"]],
            "columns": [_column("rank", "Rank", format="integer"), _column("label", "Candidate label"),
                        _column("uri", "Concept URI"), _column("similarity", "Cosine similarity", format="decimal")],
        })
    accepted = sum(bool(match["is_match"]) for match in matches)
    return _report("Candidate ranking", "What was proposed, and what was accepted?", cards=[
        {"label": "Mapping attempts", "value": len(matches), "format": "integer"},
        {"label": "Accepted findings", "value": accepted, "format": "integer", "tone": "reference"},
        {"label": "Abstained findings", "value": len(matches) - accepted, "format": "integer"},
    ], tables=[{
        "title": "Top-1 proposal and decision for every finding", "rows": rows,
        "columns": [_column("number", "Finding", format="integer"), _column("expression", "Input expression"),
                    _column("polarity", "Polarity"), _column("label", "Top-1 label"),
                    _column("similarity", "Cosine", format="decimal"),
                    _column("threshold", "Threshold", format="threshold"),
                    _column("margin", "Top-1 − top-2", format="decimal"),
                    _column("decision", "Decision", format="badges")],
    }, *alternatives], notes=[
        "Accepted means top-1 cosine ≥ threshold. It does not mean agreement with a reference URI; this case has no reference annotations.",
        "The margin describes separation from the second retained candidate. It is undefined (—) with fewer than two retained candidates, and is not used for acceptance.",
        "Scores are displayed to six decimals; the decision and exported trace use unrounded values. Colours identify decisions or rank, not clinical confidence.",
    ])


def inference_html(*, matches: Sequence[Record], counts: Record,
                   present_concepts: Sequence[Record], absent_concepts: Sequence[Record],
                   conflicting_uris: Sequence[str]) -> str:
    """Show the prepared inference payload alongside abstentions and conflicts."""
    rows = [
        {"polarity": kind, **concept, "conflict": "Yes" if concept["uri"] in conflicting_uris else "No"}
        for kind, concepts in (("present", present_concepts), ("absent", absent_concepts))
        for concept in concepts
    ]
    abstentions = [{"expression": match["input_symptom"], "polarity": match["kind"],
                   "proposal": match["mapped_symptom"], "reason": match["decision_reason"]}
                  for match in matches if not match["is_match"]]
    tables: list[TableSpec] = [{
        "title": "Accepted concepts prepared for inference", "rows": rows,
        "description": "One entry per accepted URI within each polarity; several findings may contribute to the same entry.",
        "columns": [_column("polarity", "Polarity"), _column("label", "Concept label"),
                    _column("uri", "Concept URI"), _column("conflict", "In both polarities?")],
    }]
    if abstentions:
        tables.append({
            "title": "Findings not forwarded as accepted concepts", "rows": abstentions,
            "columns": [_column("expression", "Input expression"), _column("polarity", "Polarity"),
                        _column("proposal", "Unaccepted top-1 proposal"), _column("reason", "Decision reason")],
        })
    conflict_note = (
        "Polarity conflicts are present: the same URI was accepted as both present and absent. Both entries are retained; export is not blocked and no conflict is resolved automatically."
        if conflicting_uris else "No accepted concept occurs in both polarity lists in this case."
    )
    return _report("Inference preparation", "What will the next stage receive?", cards=[
        {"label": "Prepared findings", "value": counts["extracted_count"], "format": "integer"},
        {"label": "Accepted findings", "value": counts["mapped_count"], "format": "integer"},
        {"label": "Abstained findings", "value": counts["unmapped_count"], "format": "integer"},
        {"label": "Conflicting concept URIs", "value": len(conflicting_uris), "format": "integer"},
    ], tables=tables, notes=[
        conflict_note,
        "The cards count findings; the table lists concepts deduplicated within polarity. These are different counting units.",
        "Notebook 03 currently consumes the accompanying label lists. URI/label entries are also exported for an explicit concept identity.",
    ])


def export_html(trace: Record, trace_path: Path, inputs_path: Path, trace_sha: str) -> str:
    """Describe artifacts after successful writes; do not write or verify files."""
    return _report("Export", "Which artifacts were saved?", tables=[{
        "title": "Saved files", "rows": [
            {"file": trace_path.name, "purpose": "All mapping attempts, candidates, decisions and provenance", "path": str(trace_path)},
            {"file": inputs_path.name, "purpose": "Accepted concepts and labels grouped by polarity", "path": str(inputs_path)},
        ], "columns": [_column("file", "File"), _column("purpose", "Purpose"), _column("path", "Saved location")],
    }, _fields("Trace identity and artifact link", [
        ("Case identifier", trace["case_id"]), ("Created at (UTC)", trace["created_at"]),
        ("Trace schema", trace["schema_version"]), ("Execution status", trace["status"]),
        ("Trace SHA-256 stored in inference inputs", trace_sha),
    ], collapsed=True)], notes=[
        "The inference-input file records the trace SHA-256 and the same case identifier, linking the two saved artifacts.",
        "Later exports overwrite these fixed paths. Completed records execution, not mapping correctness or conflict resolution.",
    ])
