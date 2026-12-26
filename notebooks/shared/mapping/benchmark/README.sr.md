# Kod benchmarka semantičkog mapiranja

[English](README.md) | **Srpski** · [Nazad na semantičko mapiranje](../README.sr.md)

| Fajl | Šta radi |
|---|---|
| `inputs.py`, `types.py` | Učitavaju i proveravaju konfiguracije i test slučajeve |
| `models.py` | Učitava model i mapira sve izraze |
| `candidates.py`, `metrics.py`, `protocol.py` | Porede odgovore sa tačnim |
| `thresholds.py`, `selective.py` | Dele podatke i biraju prag ([metod](threshold-policies.sr.md)) |
| `diagnostics.py` | Prihvaćena i pogrešna mapiranja za svaki prag |
| `runs.py`, `comparison.py` | Nalaze sačuvana pokretanja i porede modele |
| `exports.py` | Čuva rezultate |
| `report.py`, `threshold_report.py`, `comparison_report.py` | Tabele i slike notebookova 01, 02 i 03 |

- Zbog promene praga ili tabele model se ne pokreće ponovo: notebookovi 02 i 03 čitaju sačuvane rezultate.
- Sačuvani rezultati se nikada ne prepisuju.
- Svaki rezultat beleži otiske koda i podataka od kojih je nastao.
