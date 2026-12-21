# Zaključivanje o bolestima (faza 03)

[English](README.md) | **Srpski**

Rangira kandidate bolesti na osnovu prihvaćenih simptoma, uz težine po IC, i
isključuje bolesti koje imaju simptom prijavljen kao odsutan. Koriste ga
pipeline notebook [`03-inference-and-scoring.ipynb`](../../pipeline/execution/03-inference-and-scoring.ipynb)
i [benchmark zaključivanja o bolestima](../../benchmarks/disease-inference/README.sr.md).

| Modul | Odgovornost |
|---|---|
| `scoring.py` | Pravila bodovanja u Python-u (`score_profiles`), intervali ranga i grupe izjednačenih (`annotate_ranks`). Bez pristupa bazi. |
| `graph.py` | Pristup Neo4j samo za čitanje: upit pipeline-a u `queries/disease-inference.cyp`, broj bolesti povezanih sa svakim simptomom i IC težine simptoma. |
| `report.py` | Izveštaji notebooka 03: ulazi, veze simptoma, rangirane i isključene bolesti, izvoz. |
| `benchmark/` | Zamrznut snimak grafa, test scenariji, evaluacija i izveštaji. |

Pipeline boduje Cypher upitom, a benchmark boduje zamrznut snimak funkcijom
`scoring.score_profiles`. Pri izvozu snimka oba načina se izvršavaju na svakom
slučaju benchmarka i moraju da se slažu.

Skorovi rangiraju bolesti; nisu verovatnoće. Bolesti sa jednakim skorom model ne
može da razlikuje, pa svaka rangirana bolest ima interval ranga i grupu
izjednačenih.
