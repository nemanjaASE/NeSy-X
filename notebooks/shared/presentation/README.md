# Look of tables and cards

**English** | [Srpski](README.sr.md) · [Back to shared code](../README.md)

Gives all notebooks the same look. It only shows values and never calculates them.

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

| File | What it does |
|---|---|
| `styles.py` | Colours and spacing; change the look here |
| `rendering.py` | Builds the tables; `render_report` joins several tables, cards and notes |
| `types.py` | All options for columns, tables and cards |

- Column formats: `text`, `integer`, `decimal`, `percent`, `threshold`, `badges`.
- Percentages are given as fractions: `0.9` is shown as `90.00%`.
- A missing value (`None`) is shown as a dash.
