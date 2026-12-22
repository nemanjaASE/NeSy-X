"""Render declared values and tables without computing domain metrics."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from html import escape
from numbers import Integral, Real
from typing import Any

from .styles import REPORT_CSS
from .types import CardSpec, ColumnSpec, ReportSectionSpec, TableSpec, Tone, ValueFormat

_FORMATS = {"text", "integer", "decimal", "percent", "threshold", "badges"}
_TONES = {"neutral", "reference", "selected"}


def _tone(value: Tone) -> str:
    if not isinstance(value, str) or value not in _TONES:
        raise ValueError("Tone must be 'neutral', 'reference', or 'selected'.")
    return value


def _formatted(value: Any, kind: ValueFormat, precision: int | None = None) -> str:
    """Format one value as plain text; reject ambiguous or non-finite numbers."""
    if not isinstance(kind, str) or kind not in _FORMATS - {"badges"}:
        raise ValueError(f"Unsupported value format: {kind!r}.")
    if precision is not None and (type(precision) is not int or not 0 <= precision <= 15):
        raise ValueError("Precision must be an integer between 0 and 15.")
    if value is None:
        return "—"
    if kind == "text":
        return str(value)
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError("Numeric columns require finite numbers or None.")
    if kind == "integer":
        if not isinstance(value, Integral):
            raise ValueError("Integer columns require integer values.")
        return f"{value:,}"
    digits = precision if precision is not None else (2 if kind == "percent" else 6)
    if kind == "percent":
        return f"{value * 100:.{digits}f}%"
    return f"{value:.{digits}f}"


def _cell(row: Mapping[str, Any], column: ColumnSpec) -> str:
    """Render one cell with escaped text and optional source counts."""
    value = row[column["key"]]
    kind = column.get("format", "text")
    if kind == "badges":
        if not isinstance(value, (list, tuple)):
            raise ValueError("Badge columns require a list or tuple of badge specifications.")
        body = " ".join(
            f'<span class="badge {_tone(badge.get("tone", "neutral"))}">{escape(str(badge["label"]))}</span>'
            for badge in value
        ) or "—"
    else:
        content = escape(_formatted(value, kind, column.get("precision")))
        body = f'<span class="rate">{content}</span>' if kind == "percent" else content
    if kind == "threshold" and value is not None:
        body = f'<span class="threshold" title="{escape(repr(value))}">{body}</span>'
    numerator = column.get("numerator_key")
    denominator = column.get("denominator_key")
    if (numerator is None) != (denominator is None):
        raise ValueError("Numerator and denominator keys must be provided together.")
    if numerator is not None and denominator is not None:
        a = _formatted(row[numerator], "integer")
        b = _formatted(row[denominator], "integer")
        body += f'<span class="count">{escape(a)} / {escape(b)}</span>'
    return body


def _cell_class(column: Mapping[str, Any]) -> str:
    """Alignment class of a column; ``nowrap`` keeps short labels such as codes and badges on one line."""
    align = "text-cell" if column.get("format", "text") in {"text", "badges"} else "number-cell"
    return f"{align} nowrap" if column.get("nowrap") else align


def _table(spec: TableSpec, *, show_heading: bool = True) -> str:
    """Render a table fragment for inclusion in a shared report container."""
    columns = spec["columns"]
    if not columns:
        raise ValueError("A table must declare at least one column.")
    headings = []
    for column in columns:
        kind = column.get("format", "text")
        if not isinstance(kind, str) or kind not in _FORMATS:
            raise ValueError(f"Unsupported column format: {column.get('format')!r}.")
        tooltip = escape(str(column.get("help", column["label"])))
        align = _cell_class(column)
        headings.append(f'<th scope="col" class="{align}" title="{tooltip}">{escape(column["label"])}</th>')
    body = []
    for row in spec["rows"]:
        highlight_key = spec.get("highlight_key")
        highlighted = row.get(highlight_key, False) if highlight_key else False
        if type(highlighted) is not bool:
            raise ValueError("Row highlighting requires boolean values.")
        row_class = ' class="selected-row"' if highlighted else ""
        cells = []
        for index, column in enumerate(columns):
            tag = "th" if index == 0 else "td"
            scope = ' scope="row"' if index == 0 else ""
            align = _cell_class(column)
            cells.append(f'<{tag}{scope} class="{align}">{_cell(row, column)}</{tag}>')
        body.append(f'<tr{row_class}>{"".join(cells)}</tr>')
    if not body:
        body.append(f'<tr><td colspan="{len(columns)}" class="empty">No rows available.</td></tr>')
    sample = ""
    if "sample_size" in spec:
        sample = f'<span class="sample">n = {_formatted(spec["sample_size"], "integer")}</span>'
    title = escape(spec["title"])
    description = escape(spec.get("description", ""))
    heading = f'<h3>{title} {sample}</h3>' if show_heading else sample
    section = (
        f'<section>{heading}<p class="group-note">{description}</p>'
        f'<div class="table-scroll"><table><caption class="sr-only">{title}</caption>'
        f'<thead><tr>{"".join(headings)}</tr></thead><tbody>{"".join(body)}</tbody></table></div></section>'
    )
    if spec.get("collapsed", False):
        return f'<details><summary>{title}</summary>{section}</details>'
    return section


def _section(spec: ReportSectionSpec) -> str:
    """Render a figure and its tables without creating another report shell."""
    title = escape(spec["title"])
    collapsed = spec.get("collapsed", False)
    parts = ['<section class="report-section">']
    if not collapsed:
        parts.append(f"<h3>{title}</h3>")
    if spec.get("description"):
        parts.append(f'<p class="group-note">{escape(spec["description"])}</p>')
    if "image_data_url" in spec:
        source = spec["image_data_url"]
        if not source.startswith("data:image/png;base64,"):
            raise ValueError("Report images must be embedded PNG data URLs.")
        parts.append(
            f'<figure class="report-figure"><img src="{escape(source, quote=True)}" '
            f'alt="{escape(spec["image_alt"], quote=True)}" /></figure>'
        )
    parts.extend(_table(table) for table in spec["tables"])
    parts.append("</section>")
    body = "".join(parts)
    return f"<details><summary>{title}</summary>{body}</details>" if collapsed else body


def render_report(
    *, title: str, tables: Sequence[TableSpec], subtitle: str = "",
    eyebrow: str = "NeSy-X", cards: Sequence[CardSpec] = (), notes: Sequence[str] = (),
    sections: Sequence[ReportSectionSpec] = (),
) -> str:
    """Return a self-contained, styled HTML report from explicit specifications.

    Optional sections embed figures and tables inside the same report shell.
    Text is escaped, None is shown as an em dash, and input data are not mutated.
    Percentages must be fractions (0.85 means 85%). Threshold formatting changes
    display precision only; its original representation is available on hover.
    Tables and rows retain their supplied order. Missing row keys raise KeyError;
    invalid formats, numbers, tones, or highlight values raise ValueError.

    Use the return value with IPython.display.HTML or save it inside an HTML
    document. There is no JavaScript, network, pandas, or IPython dependency.
    This function does not infer metric meanings or calculate benchmark scores.
    """
    parts = [
        f'<style>{REPORT_CSS}</style><article class="nesy-result">',
        f'<div class="eyebrow">{escape(eyebrow)}</div><h2>{escape(title)}</h2>',
        f'<p class="context">{escape(subtitle)}</p>',
    ]
    if cards:
        parts.append('<div class="cards">')
        for card in cards:
            tone = _tone(card.get("tone", "neutral"))
            value = _formatted(card["value"], card.get("format", "text"), card.get("precision"))
            parts.append(f'<div class="summary-card {tone}"><span>{escape(card["label"])}</span><strong>{escape(value)}</strong></div>')
        parts.append('</div>')
    parts.extend(
        _table(table, show_heading=len(tables) != 1 or table["title"] != title)
        for table in tables
    )
    parts.extend(_section(section) for section in sections)
    if notes:
        parts.append('<div class="notes">' + ''.join(f'<p>{escape(note)}</p>' for note in notes) + '</div>')
    parts.append('</article>')
    return ''.join(parts)


def render_table(
    *, title: str, rows: Sequence[Mapping[str, Any]], columns: Sequence[ColumnSpec],
    subtitle: str = "", highlight_key: str | None = None,
) -> str:
    """Render a standalone table using the same theme as multi-table reports.

    See render_report and ColumnSpec for value-format and error contracts.
    """
    table: TableSpec = {"title":title, "rows":rows, "columns":columns}
    if highlight_key is not None:
        table["highlight_key"] = highlight_key
    return render_report(title=title, subtitle=subtitle, tables=[table])
