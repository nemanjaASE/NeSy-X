# Benchmark za objašnjenja

[English](README.md) | **Srpski** · [Nazad na benchmarkove](../README.sr.md)

**Pitanje:** koji jezički model najvernije prenosi rezultat UQM-a?

Na primer, ako se dve bolesti ne mogu razlikovati, tekst ne sme da kaže da je jedna od njih najverovatnija.

## Rezultat

**Prvi deo: automatske provere** 60 tekstova po modelu ([detalji](comparisons/selection/20261225T210426Z-998aadf1/comparison.md))

| Model | Prošlo iz prvog pokušaja | Prošlo na kraju | Sekundi po slučaju |
|---|---:|---:|---:|
| **Gemma 4 12B** | 60 / 60 | 60 / 60 | 4,0 |
| MedGemma 2 E4B | 60 / 60 | 60 / 60 | 3,6 |
| Qwen 3.5 9B | 60 / 60 | 60 / 60 | 5,3 |
| Granite 4.1 8B | 52 / 60 | 60 / 60 | 4,7 |
| Ministral 3 14B | 40 / 60 | 59 / 60 | 9,9 |

Prva tri modela su ovde jednako dobra. Koristi se **Gemma 4 12B**, jer je pipeline već koristi za izdvajanje
simptoma. Ovo pravilo je utvrđeno pre prvog pokretanja.

**Drugi deo: poređenje sa činjenicama** za 20 novih tekstova modela Gemma 4 12B. Status, vodeće bolesti i razlozi za
sumnju tačni su u svih 20. Četiri teksta imaju manji problem:

| Slučaj | Problem |
|---|---|
| R005 | Jedna nejasna rečenica o tome šta treba pitati. |
| R007 | Kaže da nema neobjašnjenih simptoma „ovih bolesti“, umesto simptoma pacijenta. |
| R010 | Kaže da pacijent nije pomenuo druge simptome, a ima sve simptome obe bolesti. |
| R019 | Ne kaže da je pacijent poricao simptom koji je pročitan kao steatorrhea. |

U devet tekstova jedan deo kaže da simptom nije pomenut, a drugi navodi reči pacijenta za taj simptom koje sistem
nije razumeo. To potiče iz ulaza, a ne od modela.

**Tekstove je poredio AI asistent, a ne čovek.** [`reading-form.xlsx`](reading-form.xlsx) je spreman za lekara.

## Kako je testirano

- Svaki slučaj je ono što model dobija u pipeline-u. Slučajevi potiču iz razvojnog dela
  [UQM benchmarka](../uqm/README.sr.md), podjednako za svaki status.
- Tekst prolazi ako navodi status, vodeću bolest, svaku isključenu bolest i prvo pitanje, ne dodaje ništa svoje i ne
  meša ono što je pacijent rekao sa onim što je sistem razumeo.
- Ako tekst ne prođe, model dobija objašnjenje i piše ponovo, najviše tri puta. Modeli se porede po prvom pokušaju.

## Notebookovi

| Notebook | Šta radi |
|---|---|
| `01-run-models` | Pokreće modele i čuva tekstove u `results/`. |
| `02-compare-models` | Proverava tekstove i čuva poređenje u `comparisons/`. |

## Ograničenja

- Slučajevi potiču iz grafa znanja, a ne od stvarnih pacijenata.
- Provere ne vide sve: u slučaju S049 tekst izostavlja da bi druga bolest mogla da vodi.
- Benchmark ne pokazuje da li objašnjenja pomažu lekarima.
