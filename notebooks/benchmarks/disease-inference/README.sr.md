# Eksperimenti zaključivanja o bolestima

[English](README.md) | **Srpski**

[Nazad na benchmarkove](../README.sr.md)

Ovaj benchmark ocenjuje korak simboličkog zaključivanja u NeSy-X: rangiranje
kandidat-bolesti na osnovu poklopljenih simptoma ponderisanih IC težinama i
isključivanje bolesti koje sadrže simptom prijavljen kao odsutan. Pipeline
notebook za jedan slučaj,
[`03-inference-and-scoring.ipynb`](../../pipeline/execution/03-inference-and-scoring.ipynb),
koristi ista pravila preko `shared/inference/scoring.py`.

## Redosled pokretanja

1. `00-export-snapshot.ipynb` (potreban Neo4j). Izvozi zamrznut snimak svih
   bolesti sa simptomima, svih `Symptom` čvorova i njihovih IC težina. Svaki test
   slučaj iz benchmarka se boduje i Cypher upitom iz pipeline-a i Python
   implementacijom (u paralelnim vezama); snimak se čuva samo ako se oba
   poklapaju. Ponovo ga pokreni samo kada se graf ili težine promene;
   `OVERWRITE = False` štiti postojeći snimak. Isti snimak koristi i
   [UQM benchmark](../uqm/README.sr.md).
2. `01-inference-benchmark.ipynb` (bez baze). Ocenjuje scenarije nad snimkom,
   prikazuje izveštaje i čuva pokretanje.

## Organizacija fajlova

- `datasets/disease-profiles.json`: zamrznut snimak (bolest → URI-ji simptoma, nazivi simptoma i IC težine).
- `datasets/dataset-manifest.json`: otisak snimka, statistika profila, otisak upita iz pipeline-a i rezultat provere jednakosti.
- `configs/<name>.json`: `min_match`, pragovi za Hit@k, broj sačuvanih najboljih kandidata i podešavanja scenarija isključivanja.
- `results/<config>/<run_id>/`: `inference-benchmark-results.json` i `results.md`. JSON fajl je veliki i nije u git-u; notebook 01 ga ponovo pravi.

Cypher upit koji koristi pipeline nalazi se u `notebooks/shared/inference/queries/disease-inference.cyp`.

## Scenariji

Test slučajevi nastaju direktno iz snimka. Svaka bolest sa bar `min_match`
simptoma je ciljna bolest, a njen spisak simptoma je ulaz.

| Scenario | Ulaz za svaku bolest |
|---|---|
| All symptoms reported (`full`) | Ceo spisak simptoma; jedan test slučaj po bolesti. |
| One symptom missing (`drop_1`) | Svaki simptom se izostavi po jednom; jedan slučaj po simptomu. |
| Two symptoms missing (`drop_2`) | Svaki par simptoma se izostavi po jednom; bolesti sa tri ili više simptoma. |
| Absent-symptom filter (`exclusion`) | Ceo spisak i jedan odsutan simptom koji pripada samo sličnoj bolesti. |

Nijedan simptom se ne bira proizvoljno, pa rezultati ne zavise od redosleda
čuvanja simptoma. Svaka bolest vredi isto: njeni test slučajevi dele jednu
jedinicu težine (za bolest sa četiri simptoma svaki `drop_1` slučaj vredi četvrtinu).

## Rezultati i izjednačeni skorovi

Svaki test slučaj spada u jednu od četiri kategorije: **Correct** (tačna bolest
je sama na prvom mestu), **Cannot decide** (deli najveći skor sa drugim
bolestima), **Wrong** (druga bolest je rangirana više ili tačna nije rangirana) i
**No answer** (nijedna bolest nema `min_match` poklopljenih simptoma; namerno
uzdržavanje, a ne greška rangiranja).

Bolesti sa jednakim skorom nemaju definisan redosled. Zato za Top-k (tačna bolest
je među prvih k predloga) svaki test slučaj dobija odgovor **Yes, certainly** (u
svakom redosledu izjednačenih bolesti), **Maybe** (samo u nekim redosledima) ili
**No**; tri udela se sabiraju u 100%. JSON rezultat ih čuva kao `pessimistic`
(da), `optimistic` (da ili možda) i prosek za slučajan redosled (`expected`).

## Ograničenja

Scenariji su izvedeni iz samih ontoloških profila, pa mere rangiranje pri
idealnom ili smanjenom ulazu, a ne kliničku tačnost. Scenario isključivanja
uspeva po konstrukciji: proverava logiku filtera, a ne posledice pogrešnog ili
nesigurnog odsutnog simptoma. Skorovi rangiraju bolesti; nisu verovatnoće.
