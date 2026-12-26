# Benchmark za objašnjenja

[English](README.md) | **Srpski**

[Nazad na benchmarkove](../README.sr.md)

## Svrha

U poslednjem koraku sistema NeSy-X jezički model pretvara zaključke UQM-a u tekst za lekara. Model
pritom ne sme sam da donosi zaključke. Zato ovaj benchmark ne pita da li je bolest tačna, nego:

1. Koji od pet lokalnih modela najvernije prenosi zaključke UQM-a?
2. Da li su tekstovi izabranog modela tačni i jasni čitaocu?

**Primer.** UQM zaključuje da se *ornithosis* i *Haverhill fever* ne mogu razlikovati.

| Tekst | Veran? |
|---|---|
| „Ornithosis i Haverhill fever ne mogu da se razlikuju.“ | Da |
| „Najverovatnija bolest je ornithosis.“ | Ne: jedna bolest je izostavljena i rezultat zvuči sigurno |

## Podaci

| Skup | Slučajeva | Čemu služi |
|---|---:|---|
| Skup za izbor modela | 60 | Automatske provere svih modela |
| Skup za čitanje | 20 | Poređenje tekstova sa činjenicama, samo sa izabranim modelom |

Svaki slučaj je ulaz koji model dobija u pipeline-u: status, simptomi, bolesti, razlozi za sumnju i
pitanja. Slučajevi potiču iz razvojnog dela [UQM benchmarka](../uqm/README.sr.md); njegov test deo se
ne koristi. Sva četiri statusa su jednako zastupljena, retki razlozi za sumnju su namerno uključeni,
a nijedna ciljna bolest se ne ponavlja.

## Metod

**Prvi deo: automatske provere.** Svaki model piše tekst za svih 60 slučajeva, istim postupkom kao u
notebooku 05 pipeline-a. Tekst prolazi ako

- navodi status, vodeću bolest, svaku isključenu bolest i prvo pitanje;
- ne dodaje bolest, simptom, skor ili interni izraz;
- ne prenosi mogući nesporazum u pogrešnom smeru.

Ako neka provera ne prođe, modelu se kaže zašto i on piše ponovo, najviše tri puta. Modeli se porede
po **prvom** pokušaju, jer kasnije tekstove pišu pošto su im problemi već navedeni. Benchmark
prepoznaje sve bolesti iz grafa znanja, pa nalazi i izmišljenu bolest koje nije bilo u rangiranju.

Pravilo izbora je utvrđeno pre prvog pokretanja: među modelima koji se ne razlikuju jasno od prvog
uzima se Gemma 4 12B ako je među njima, jer je pipeline već koristi za izdvajanje simptoma; u
suprotnom onaj sa najviše tekstova koji su na kraju prošli.

**Drugi deo: čitanje.** Provere porede imena i obavezne delove, a ne smisao svake rečenice. Zato
se 20 novih tekstova čita uporedo sa činjenicama, uz dva pitanja: da li je sve tačno preneto i da li
je tekst jasan? Do sada je to uradio AI asistent, a ne čovek.

## Rezultati

**Prvi deo** (prompt `explanation-prompt-v4`, poređenje `20261225T210426Z-998aadf1`):

| Model | Prošlo iz prvog pokušaja | Prošlo na kraju | Sekundi po slučaju |
|---|---:|---:|---:|
| Gemma 4 12B | 60 / 60 | 60 / 60 | 4,0 |
| MedGemma 2 E4B | 60 / 60 | 60 / 60 | 3,6 |
| Qwen 3.5 9B | 60 / 60 | 60 / 60 | 5,3 |
| Granite 4.1 8B | 52 / 60 | 60 / 60 | 4,7 |
| Ministral 3 14B | 40 / 60 | 59 / 60 | 9,9 |

Tri modela su prošla sve provere, pa ovaj skup ne pokazuje koji je od njih najbolji; po gornjem
pravilu koristi se **Gemma 4 12B**. Granite i Ministral su uglavnom ostavljali prazne delove kada
nijedna bolest ne može da se predloži.

Tekst koji prođe provere ne mora da bude potpun. Čitanje 16 tekstova modela Gemma 4 12B pokazalo je
propuste koje provere ne vide. U slučaju S049, na primer, tekst ne kaže da bi druga bolest vodila
da je neprepoznati simptom bio prepoznat.

**Drugi deo** (pokretanje `20261225T210717Z-2253a73b`): svih 20 tekstova modela Gemma 4 12B prošlo je
provere. Zatim je AI asistent, koji nije među poređenim modelima, uporedio svaku rečenicu sa
činjenicama. Status, vodeće bolesti i razlozi za sumnju tačni su u svih 20 tekstova. Tri teksta imaju
po jednu netačnu rečenicu, a jedan je nejasan:

| Slučaj | Problem |
|---|---|
| R007 | Kaže da nijedan simptom „ovih bolesti“ nije ostao neobjašnjen, umesto nijedan simptom pacijenta. |
| R010 | „No other symptoms were mentioned by the patient for these diseases“: pacijent ima sve simptome obe bolesti. |
| R019 | Ne kaže da je pacijent poricao simptom koji je pročitan kao steatorrhea. |
| R005 | Nejasno: predlaže pitanje o simptomima „to see if“ su „were reported“. |

U devet tekstova jedan deo kaže da pacijent nije pomenuo neki simptom, a drugi navodi pacijentove reči
za taj simptom, koje sistem nije prepoznao ili ih je pročitao kao drugi simptom. To potiče iz ulaza, a
ne od modela.

Tekstove još nije čitao čovek. [`reading-form.xlsx`](reading-form.xlsx) je spreman za lekara.

## Ograničenja

- Slučajevi su napravljeni iz grafa znanja; to nisu opisi stvarnih pacijenata.
- Statusi su jednako zastupljeni, pa brojevi ne pokazuju učestalost u stvarnoj upotrebi.
- Pipeline istim proverama ispravlja tekst. Zato udeo tekstova koji su na kraju prošli pokazuje da
  ispravljanje radi, a ne da su tekstovi istiniti; tome služi drugi deo.
- Benchmark ne pokazuje da li objašnjenja pomažu lekaru da odluči. Za to bi bila potrebna studija sa
  lekarima.

## Pokretanje

| Notebook | Šta radi? |
|---|---|
| `01-run-models.ipynb` | Pokreće modele (Ollama) i čuva njihove tekstove u `results/`. |
| `02-compare-models.ipynb` | Proverava sačuvane tekstove i čuva poređenje u `comparisons/`. |

Slučajevi su već napravljeni. Mogu se ponovo napraviti komandom
`python -m shared.explanation.benchmark.build` iz direktorijuma `notebooks`; izvori su zapisani u
`datasets/dataset-manifest.json`. Kod je u [`shared/explanation/`](../../shared/explanation/README.sr.md).
