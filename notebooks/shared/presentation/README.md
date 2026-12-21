# Shared notebook presentation

**English** | [Srpski](README.sr.md)

Use this package to display different results with one consistent style.
It requires only the Python standard library. Notebook display uses IPython.

```python
from IPython.display import HTML, display
from shared.presentation import render_table

rows = [{"threshold": 0.9, "accepted": 80, "cases": 100, "acceptance_rate": 0.8}]
columns = [
    {"key": "threshold", "label": "Threshold", "format": "threshold"},
    {"key": "acceptance_rate", "label": "Acceptance (%)", "format": "percent",
     "numerator_key": "accepted", "denominator_key": "cases"},
]
display(HTML(render_table(title="Example results", rows=rows, columns=columns)))
```

`render_report(title=..., tables=..., cards=..., notes=...)` combines multiple
tables, summary cards, notes, and optional collapsed tables in one container.
Each table supplies `title`, `rows`, and `columns`; optional fields are
`description`, `sample_size`, `collapsed`, and `highlight_key`.
See `types.py` for the complete contracts.

## Formatting contract

- Column `format` is one of `text`, `integer`, `decimal`, `percent`, `threshold`,
  or `badges`. The default is `text`; numeric meanings are never guessed.
- `percent` expects fractions: `0.9` renders as `90.00%`.
- `decimal` and `threshold` default to six decimals. `precision` overrides the
  display precision. Threshold hover text retains the original representation.
- `None` renders as an em dash. Zero remains zero; NaN and infinity are rejected.
- `numerator_key` and `denominator_key` show existing counts under a value;
  the renderer does not calculate the ratio.
- Badge rows contain lists of `{label, tone}` records. Card and badge tones are
  `neutral`, `reference`, or `selected`.
- A table's `highlight_key` names a boolean field in each row. Row and column
  order are preserved, inputs are not mutated, and all textual values are escaped.
- Missing data keys raise `KeyError`; invalid declared formats or numeric values
  raise `ValueError`. Empty tables display an explicit message.

## Files and responsibilities

| File | Responsibility |
|---|---|
| `styles.py` | Shared colors, spacing, cards, badges, and table styles |
| `rendering.py` | Generic value formatting and HTML rendering |
| `types.py` | Explicit column, table, badge, and card contracts |
| `../benchmark/threshold_report.py` | Domain-specific labels and table specifications for notebook 02 |

Notebook 02 uses `threshold_report.inputs_html`, `selection_html`,
`development_table_html`, and `test_comparison_html`. Its calculations and
scientific plots remain in the benchmark modules. The earlier
`shared.mapping.benchmark.diagnostics.development_table_html` call remains supported.

Change `styles.py` to restyle participating reports. To add a new result type,
prepare its table specification and call the renderer. Arbitrary report JSON
needs an explicit mapping to these contracts; no automatic interpretation of
metrics or calculation of new scores is performed.

Restart the notebook kernel after editing shared modules. Existing Markdown,
CSV, JSON, PNG, and SVG exports remain available; this package adds notebook HTML
presentation. Other notebooks can adopt it separately.
