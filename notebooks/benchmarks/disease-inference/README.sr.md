# Benchmark zaključivanja o bolestima

[English](README.md) | **Srpski** · [Nazad na benchmarkove](../README.sr.md)

**Pitanje:** kada sistem dobije simptome poznate bolesti, da li je stavlja na prvo mesto?

## Rezultat

| Zadati simptomi | Tačno | Deli prvo mesto | Pogrešno | Bez odgovora |
|---|---:|---:|---:|---:|
| Svi | 80,4% | 19,6% | 0,0% | 0,0% |
| Jedan nedostaje | 58,0% | 10,3% | 4,4% | 27,4% |
| Dva nedostaju | 57,4% | 6,8% | 10,4% | 25,3% |

Sa svim simptomima sistem nikada ne greši, ali svaka peta bolest deli prvo mesto sa nekom drugom. Kada simptomi
nedostaju, češće ne daje odgovor nego što daje pogrešan.

Simptom koji pacijent poriče isključio je sličnu bolest i zadržao pravu u svih 1.263 slučaja. To pokazuje samo da
pravilo radi kako je napisano.

Detalji: [`results.md`](results/ic-sqrt-min2/20261221T172942Z-46c7a4b0/results.md).

## Kako je testirano

- Testirane su sve 424 bolesti sa bar dva simptoma. Bolesti sa jednim simptomom se nikada ne predlažu.
- Simptomi se izostavljaju jedan po jedan, a kod bolesti sa tri ili više simptoma i u parovima. Ništa se ne bira
  nasumično.
- Svaka bolest se računa jednako, bez obzira na broj slučajeva.
- **Bez odgovora** znači da se sa svakom bolešću poklapa manje od dva simptoma.

## Notebookovi

| Notebook | Šta radi |
|---|---|
| `00-export-snapshot` | Čuva kopiju grafa i proverava da benchmark boduje bolesti isto kao pipeline. Potreban je Neo4j. Ponovo se pokreće samo ako se graf promeni. |
| `01-inference-benchmark` | Rangira bolesti za svaki slučaj i čuva `results/`. |

## Ograničenja

- Slučajevi potiču iz grafa znanja, a ne od stvarnih pacijenata, pa ovo nije tačnost dijagnoze.
- Uticaj pogrešno pročitanog odsutnog simptoma ne testira se ovde, nego u [UQM benchmarku](../uqm/README.sr.md).
