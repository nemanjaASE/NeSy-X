# Benchmark semantičkog mapiranja

[English](README.md) | **Srpski** · [Nazad na benchmarkove](../README.sr.md)

**Pitanje:** koji model najbolje povezuje reči pacijenta sa pravim simptomom u ontologiji?

## Rezultat

**Koliko često je pravi simptom najsličniji**, test deo ([detalji](comparisons/20261221T144841Z-1de5f311/comparison.md))

| Model | Slovne greške | Sinonimi | Parafraze |
|---|---:|---:|---:|
| **E5, kao u pipeline-u** | 93,2% | 29,5% | 54,9% |
| E5 sa prefiksom `query:` | **97,0%** | 37,2% | 60,8% |
| SapBERT | 85,9% | **44,9%** | **78,4%** |
| Harrier | 76,9% | 30,8% | 72,5% |
| MiniLM | 70,7% | 30,8% | 52,9% |
| PubMedBERT | 67,1% | 42,3% | 58,8% |

**Model iz pipeline-a sa pragom 0,90**

| Grupa | Tačno | Pogrešno | Nije prihvaćeno |
|---|---:|---:|---:|
| Slovne greške (1.072) | 921 | 34 | 117 |
| Sinonimi (78) | 23 | 48 | 7 |
| Parafraze (51) | 21 | 13 | 17 |
| Nema odgovarajućeg simptoma (17) | – | 1 | 16 |

Model iz pipeline-a je dobar kod slovnih grešaka, a slab kod sinonima, gde je većina prihvaćenih odgovora pogrešna.
Nijedan model nije najbolji u svim grupama. UQM postoji da bi primetio takve greške.

**Preostaje:** 71 izraz koji je napisao model za izdvajanje simptoma biće dodat posle
[stručnog pregleda](expert-review-expressions.xlsx).

## Kako je testirano

- Ontologija ima 894 simptoma, a test skup 4.920 izraza ([skup podataka](datasets/README.sr.md)).
- Izraz se prihvata ako njegova sličnost dostigne prag. U suprotnom ostaje nemapiran.
- Notebook 02 za svaki model bira prag na 70% podataka i proverava ga na ostalih 30%. Pipeline koristi 0,90 (0,95 za
  simptome koje pacijent poriče), postavljeno ručno.

## Notebookovi

| Notebook | Šta radi |
|---|---|
| `01-mapping-benchmark` | Pokreće jedan model. Ponavlja se za svaku [konfiguraciju](configs/README.sr.md). |
| `02-threshold-selection` | Bira prag. Ponavlja se za svaku konfiguraciju. |
| `03-compare-models` | Poredi sve modele. |

Veliki fajlovi sa rezultatima nisu u git-u. Posle kloniranja pokreni 01 i 02 za svaku konfiguraciju, pa tek onda
notebook 03 ili UQM benchmark.

## Ograničenja

- Slovne greške su veštačke, a parafraze i izraze bez odgovarajućeg simptoma pisao je AI asistent.
- Test skup nije pregledao stručnjak.
- Podaci su bili pregledani pre podele, pa test deo nije potpuno nezavisan.
