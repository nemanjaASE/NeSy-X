# Zajednički prikaz rezultata u notebookovima

[English](README.md) | **Srpski**

Ovaj paket prikazuje različite rezultate u istom stilu. Koristi samo standardnu
Python biblioteku; za prikaz u notebooku koristi se IPython.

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

`render_report(title=..., tables=..., cards=..., notes=...)` objedinjuje više
tabela, kartice sa ključnim vrednostima, napomene i opcione sklopive tabele.
Svaka tabela dobija `title`, `rows` i `columns`. Opciona polja su
`description`, `sample_size`, `collapsed` i `highlight_key`.
Potpuni opisi ulaza nalaze se u `types.py`.

## Pravila formatiranja

- `format` kolone može biti `text`, `integer`, `decimal`, `percent`, `threshold`
  ili `badges`. Podrazumevano je `text`; značenje brojeva se ne pretpostavlja.
- `percent` prima odnos: `0.9` se prikazuje kao `90.00%`.
- `decimal` i `threshold` prikazuju šest decimala; `precision` podešava njihov
  broj u prikazu. Prelazak mišem preko praga otkriva originalnu vrednost.
- `None` se prikazuje kao crta. Nula ostaje nula. NaN i beskonačnosti nisu dozvoljeni.
- `numerator_key` i `denominator_key` prikazuju već izračunate brojeve ispod
  procenta. Renderer sam ne računa njihov odnos.
- Oznake u redovima su liste zapisa `{label, tone}`. Stil oznake ili kartice
  može biti `neutral`, `reference` ili `selected`.
- `highlight_key` označava boolean polje prema kome se red ističe. Redosled
  redova i kolona se čuva, ulaz se ne menja, a tekst se bezbedno prikazuje kao tekst.
- Nedostajući ključevi izazivaju `KeyError`; nedozvoljeni formati i numeričke
  vrednosti izazivaju `ValueError`. Prazna tabela prikazuje jasnu poruku.

## Organizacija

| Fajl | Uloga |
|---|---|
| `styles.py` | Zajedničke boje, razmaci, kartice, oznake i izgled tabela |
| `rendering.py` | Formatiranje vrednosti i generisanje HTML prikaza |
| `types.py` | Opis očekivanih kolona, tabela, oznaka i kartica |
| `../benchmark/threshold_report.py` | Nazivi i priprema konkretnih tabela za notebook 02 |

Notebook 02 poziva `threshold_report.inputs_html`, `selection_html`,
`development_table_html` i `test_comparison_html`. Računanje i naučni grafikoni
ostaju u benchmark modulima. Raniji poziv
`shared.mapping.benchmark.diagnostics.development_table_html` i dalje radi.

Za promenu zajedničkog izgleda uređuješ `styles.py`. Za novu vrstu rezultata
pripremaš opis tabela i prosleđuješ ga rendereru. Proizvoljan JSON izveštaj zahteva
da se jasno odredi kako njegova polja odgovaraju kolonama; renderer ne tumači
metrike i ne računa nove ocene.

Posle izmene zajedničkih modula restartuj kernel. Markdown, CSV, JSON, PNG i SVG
izvozi ostaju dostupni; ovaj paket dodaje HTML prikaz u notebooku. Ostali
notebookovi mogu naknadno da koriste iste komponente.
