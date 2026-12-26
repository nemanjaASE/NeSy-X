# Izgled tabela i kartica

[English](README.md) | **Srpski** · [Nazad na zajednički kod](../README.sr.md)

Daje svim notebookovima isti izgled. Samo prikazuje vrednosti i nikada ih ne računa.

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

| Fajl | Šta radi |
|---|---|
| `styles.py` | Boje i razmaci; izgled se menja ovde |
| `rendering.py` | Pravi tabele; `render_report` spaja više tabela, kartica i napomena |
| `types.py` | Sve opcije za kolone, tabele i kartice |

- Formati kolona: `text`, `integer`, `decimal`, `percent`, `threshold`, `badges`.
- Procenti se zadaju kao razlomci: `0.9` se prikazuje kao `90.00%`.
- Vrednost koja nedostaje (`None`) prikazuje se kao crtica.
