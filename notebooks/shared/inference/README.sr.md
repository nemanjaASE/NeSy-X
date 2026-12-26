# Zaključivanje o bolestima (korak 03)

[English](README.md) | **Srpski** · [Nazad na zajednički kod](../README.sr.md)

Rangira bolesti prema simptomima pacijenta i isključuje one koje imaju simptom koji pacijent poriče. Retki simptomi
vrede više od čestih. Skor nije verovatnoća.

| Fajl | Šta radi |
|---|---|
| `graph.py`, `queries/` | Čitaju graf; pipeline rangira bolesti upitom `disease-inference.cyp` |
| `scoring.py` | Ista pravila u Pythonu, rangovi i izjednačenja |
| `report.py` | Tabele notebooka 03 |
| `benchmark/` | Kod [benchmarka](../../benchmarks/disease-inference/README.sr.md) |

Pravila postoje dva puta jer benchmark radi bez baze. Provereno je da obe verzije daju isti rezultat za svaki test
slučaj.
