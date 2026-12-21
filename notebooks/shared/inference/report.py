"""Present the disease inference stage using the shared notebook report theme.

These adapters display records already produced by
``03-inference-and-scoring.ipynb``. They do not query Neo4j, rank diseases or
write files. Scores are rankings, not probabilities of a diagnosis.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from ..presentation import CardSpec, ColumnSpec, TableSpec, render_report

Record = Mapping[str, Any]


def _column(key: str, label: str, **options: Any) -> ColumnSpec:
    return {"key": key, "label": label, **options}


def _report(stage: str, title: str, *, tables: Sequence[TableSpec],
            cards: Sequence[CardSpec] = (), notes: Sequence[str] = (), subtitle: str = "") -> str:
    return render_report(eyebrow=f"NeSy-X · Pipeline 03 · {stage}", title=title,
                         subtitle=subtitle, tables=tables, cards=cards, notes=notes)


def inputs_html(mapped: Record, *, trace_verified: bool) -> str:
    """Show the accepted concepts received from semantic mapping."""
    rows = [{"polarity": kind, "label": label}
            for kind in ("present", "absent") for label in mapped[f"{kind}_symptoms"]]
    return _report("Inputs", "Which mapped symptoms enter inference?", cards=[
        {"label": "Present symptoms", "value": len(mapped["present_symptoms"]), "format": "integer"},
        {"label": "Absent symptoms", "value": len(mapped["absent_symptoms"]), "format": "integer"},
        {"label": "Mapping trace verified", "value": "yes" if trace_verified else "no"},
    ], tables=[{"title": "Accepted concepts", "rows": rows,
                "columns": [_column("polarity", "Reported polarity"), _column("label", "Ontology label")]}],
        subtitle=f"Case {mapped['case_id']}",
        notes=["Only accepted mappings arrive here. Abstained findings are recorded in the mapping trace, "
               "not in these lists."])


def symptom_links_html(mapped: Record, counts: Mapping[str, int]) -> str:
    """Show how many diseases each accepted concept is linked to in the knowledge graph."""
    rows = [{"polarity": kind, "label": concept["label"], "diseases": counts[concept["uri"]],
             "effect": "none: cannot affect any score" if counts[concept["uri"]] == 0 else ""}
            for kind in ("present", "absent") for concept in mapped[f"{kind}_concepts"]]
    unlinked = sum(1 for row in rows if row["diseases"] == 0)
    return _report("Knowledge links", "How many diseases is each symptom linked to?", cards=[
        {"label": "Accepted symptoms", "value": len(rows), "format": "integer"},
        {"label": "Linked to no disease", "value": unlinked, "format": "integer"},
    ], tables=[{"title": "Diseases linked through has_symptom", "rows": rows,
                "columns": [_column("polarity", "Reported polarity"), _column("label", "Ontology label"),
                            _column("diseases", "Linked diseases", format="integer"),
                            _column("effect", "Effect on ranking")]}],
        notes=["A present symptom linked to no disease adds nothing to any score; an absent one excludes nothing. "
               "The uncertainty module reports such symptoms."])


def _candidate_rows(candidates: Sequence[Record]) -> list[dict]:
    return [{
        "rank": (str(c["rank_best"]) if c["tie_size"] == 1 else f"{c['rank_best']}–{c['rank_worst']}"),
        "disease": c["disease"], "score": c["normalized_score"], "matched": c["match_count"],
        "total": c["total_symptom_count"], "disease_coverage": c["disease_coverage"],
        "input_coverage": c["input_coverage"], "tie_size": c["tie_size"],
        "matched_list": ", ".join(c["matched_symptoms"]), "missing_list": ", ".join(c["missing_symptoms"]),
        "blocking": ", ".join(c.get("blocking_symptoms", [])),
    } for c in candidates]


def candidates_html(included: Sequence[Record], excluded: Sequence[Record], *,
                    top_k: int, top_excluded: int) -> str:
    """Ranked included diseases (with tie groups) and the best excluded diseases."""
    top_tie = included[0]["tie_size"] if included else None
    columns = [_column("rank", "Rank"), _column("disease", "Disease"),
               _column("score", "Normalized score", format="decimal", precision=4),
               _column("matched", "Matched", format="integer"), _column("total", "Profile size", format="integer"),
               _column("disease_coverage", "Disease coverage (%)", format="decimal", precision=1),
               _column("input_coverage", "Input coverage (%)", format="decimal", precision=1),
               _column("tie_size", "Tie size", format="integer")]
    return _report("Ranking", "Which diseases are supported, and which are ruled out?", cards=[
        {"label": "Included diseases", "value": len(included), "format": "integer"},
        {"label": "Excluded by absent symptoms", "value": len(excluded), "format": "integer"},
        {"label": "Diseases tied at the top", "value": top_tie, "format": "integer"},
    ], tables=[
        {"title": f"Included diseases (top {top_k})", "rows": _candidate_rows(included[:top_k]), "columns": columns},
        {"title": "Matched and missing symptoms", "rows": _candidate_rows(included[:top_k]), "collapsed": True,
         "columns": [_column("rank", "Rank"), _column("disease", "Disease"),
                     _column("matched_list", "Matched symptoms"), _column("missing_list", "Missing symptoms")]},
        {"title": f"Excluded diseases (top {top_excluded})", "rows": _candidate_rows(excluded[:top_excluded]),
         "columns": [_column("disease", "Disease"),
                     _column("score", "Normalized score", format="decimal", precision=4),
                     _column("matched", "Matched", format="integer"), _column("blocking", "Blocking absent symptoms")]},
    ], notes=[
        "A rank such as 1–3 means the diseases share the same score; the model cannot distinguish them.",
        "Excluded diseases have at least one symptom reported as absent; they are kept so the exclusion can be explained.",
    ])


def export_html(result: Record, path: Path) -> str:
    """Describe the saved inference result after a successful write."""
    return _report("Export", "Which artifact was saved?", tables=[{
        "title": "Saved file", "rows": [{"file": path.name, "path": str(path),
                                         "purpose": "Ranked and excluded diseases with tie groups and provenance"}],
        "columns": [_column("file", "File"), _column("purpose", "Purpose"), _column("path", "Saved location")],
    }, {
        "title": "Identity and links", "collapsed": True, "rows": [
            {"field": "Case identifier", "value": result["case_id"]},
            {"field": "Mapping trace SHA-256", "value": result["mapping"]["mapping_sha256"]},
            {"field": "Mapping trace verified", "value": str(result["mapping"]["trace_verified"])},
            {"field": "Query SHA-256", "value": result["inference"]["query_sha256"]},
        ], "columns": [_column("field", "Recorded item"), _column("value", "Value")],
    }], notes=["The fixed output path holds the latest case and is overwritten by later runs."])
