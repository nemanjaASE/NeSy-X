# Zajednički kod

[English](README.md) | **Srpski**

Kod koji koriste notebookovi. U notebookovima su samo podešavanja, pozivi ovog koda i kratka objašnjenja.

| Folder ili fajl | Šta radi | Pipeline notebook |
|---|---|---|
| [`extraction/`](extraction/README.sr.md) | Nalazi simptome u tekstu pomoću jezičkog modela | 01 |
| [`mapping/`](mapping/README.sr.md) | Povezuje simptome sa ontologijom | 02 |
| [`inference/`](inference/README.sr.md) | Rangira bolesti | 03 |
| [`uqm/`](uqm/README.sr.md) | Odlučuje koliko se rezultatu može verovati | 04 |
| [`explanation/`](explanation/README.sr.md) | Objašnjava rezultat pomoću jezičkog modela | 05 |
| [`presentation/`](presentation/README.sr.md) | Zajednički izgled tabela i kartica | svi |
| `paths.py`, `files.py`, `ollama.py` | Folderi projekta, sačuvani fajlovi, lokalni jezički modeli | svi |
| `tests/` | Testovi, po jedan folder za svaki korak | – |

Folder svakog koraka ima i `report.py` (tabele koje notebook prikazuje) i `benchmark/` (kod njegovog benchmarka).

## Pravila za novi kod

- Kasniji korak sme da koristi raniji, nikada obrnuto. Benchmark koristi svoj korak, nikada obrnuto.
- Računanje ne čita fajlove, modele ni bazu; to rade posebni moduli.
- `report.py` samo prikazuje vrednosti i ne menja ih.
- Javna imena su navedena u `__init__.py`, a interna počinju sa `_`.

## Testovi

Pokreću se iz foldera `notebooks`. Baza i modeli nisu potrebni.

```bash
uv run python -m unittest discover -s shared/tests -t .
```

Posle izmene ovog koda restartuj kernel otvorenih notebookova.
