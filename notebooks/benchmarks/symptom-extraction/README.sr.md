# Benchmark izdvajanja simptoma

[English](README.md) | **Srpski**

[Nazad na benchmarkove](../README.sr.md)

## Svrha

Prvi korak sistema NeSy-X je jezički model koji čita tekst pacijenta i navodi simptome koje
pacijent **ima** i one koje **poriče**. Greška u ovom koraku prenosi se na sve naredne. Zato
ovaj benchmark odgovara na dva pitanja:

1. Sa kojim uputstvom (promptom) modeli prave najmanje grešaka?
2. Koji od pet lokalnih modela treba koristiti?

**Primer.** *„My son has a cough. I have a fever, but my back doesn't hurt.“*

| | Prisutni | Poricani |
|---|---|---|
| Očekivano | fever | backache |
| Model izdvojio | fever, **cough** | back pain |

Kašalj ima druga osoba, pa je to greška. *Back pain* je priznat naziv za *backache*. Dva od tri
izdvojena simptoma su tačna i nijedan nije propušten: F1 = 0,80.

## Podaci

| Skup | Tekstova | Namena |
|---|---:|---|
| Skup za izbor modela | 160 | Izbor prompta i modela |
| Skup za završnu proveru | 100 | Rezultat koji se prijavljuje: jedno pokretanje, samo sa izabranim promptom i modelom |

Skupovi su odvojeni jer bi rezultat na tekstovima po kojima je biran model bio previše
povoljan. Oba sadrže jednostavne tegobe, poricane simptome, simptome drugih ljudi ili iz
prošlosti, duže opise i neformalan tekst sa slovnim greškama. Očekivani simptomi su nazivi iz
ontologije simptoma (SYMP), dodeljeni po pisanim [pravilima označavanja](labelling-rules.sr.md).

Od 160 tekstova, 93 su iz test skupa master rada, koji je napisao jezički model pod nadzorom autora.
Ostalih 67 i skup za završnu proveru napisao je
AI asistent koji nije među poređenim modelima. To nisu tekstovi stvarnih pacijenata.

## Metod

1. Svaki model odgovara na svaki tekst sa svakim promptom, pod istim podešavanjima (temperatura 0,
   fiksan seed).
2. Izdvojeni simptomi se porede sa očekivanim. Simptom je tačan samo ako je tačno označeno i da li
   je prisutan ili poričen. Drugi nazivi istog značenja priznaju se po
   [utvrđenim pravilima](labelling-rules.sr.md#pravila-ocenjivanja).
3. F1, mera koja objedinjuje propuštene i pogrešno dodate simptome, računa se za svaki tekst, pa se
   uzima prosek.
4. Intervali od 95% su bootstrap intervali nad tekstovima. Razlika je jasna samo ako njen interval,
   izračunat na istim tekstovima, ne sadrži nulu.

## Rezultati na skupu za izbor modela

**Promptovi** (prosek pet modela)

| Prompt | Pravila | Primera | F1 | F1 na tuđim i ranijim simptomima |
|---|---|---:|---:|---:|
| **`extended-12`** | Iz master rada i još jedno: samo pacijent, samo sada | 12 | **0,911** | **0,768** |
| `revised-10` | Prerađena | 10 | 0,902 | 0,735 |
| `thesis-10` | Iz master rada, bez izmena | 10 | 0,891 | 0,649 |
| `thesis-0` | Iz master rada | 0 | 0,887 | 0,645 |
| `revised-0` | Prerađena | 0 | 0,887 | 0,736 |

`extended-12` je jasno bolji od prompta iz master rada (+0,021; od 0,011 do 0,031).

**Modeli** (sa promptom `extended-12`)

| Model | F1 (interval 95%) | Pomešano prisutno i poricano | Neupotrebljivi odgovori | U odnosu na prvi |
|---|---|---:|---:|---|
| **Gemma 4 12B** | **0,935** (0,908–0,960) | 0 | 0 | – |
| Qwen 3.5 9B | 0,928 (0,905–0,948) | 1 | 0 | Razlika nije jasna |
| Ministral 3 14B | 0,917 (0,885–0,945) | 1 | 0 | Razlika nije jasna |
| MedGemma 2 E4B | 0,903 (0,866–0,936) | 0 | 2 | Jasno slabiji |
| Granite 4.1 8B | 0,875 (0,836–0,909) | 1 | 0 | Jasno slabiji |

**Izbor:** Gemma 4 12B sa promptom `extended-12`. Prednost nad sledeća dva modela nije jasna; izabrana
je jer uz to nijednom nije pomešala prisutne i poricane simptome.

## Završna provera

Još nije pokrenuta. Najpre osoba sa medicinskim znanjem pregleda svih 100 tekstova i njihove oznake
([formular](expert-review-form.xlsx)). Zatim se prompt, priznati nazivi i oznake više ne menjaju, a
izabrani model se pokreće jednom.

## Ograničenja

- Tekstovi su sintetički i na engleskom; rezultati ne pokazuju tačnost na stvarnim pacijentima.
- Isti AI asistent je napisao nove tekstove, dopunu izabranog prompta i predlog priznatih naziva.
  Poslednja dva je napisao pošto je video greške na skupu za izbor modela, pa rezultati na tom skupu
  mogu biti previše povoljni.
- Skupovi su premali da razdvoje modele sličnog kvaliteta.
- Rezultati nisu uporedivi sa [testom iz master rada](../../../docs/nlp-test.md), u kojem su korišćeni
  drugi modeli, oznake i način ocenjivanja.

## Pokretanje

| Notebook | Šta radi? |
|---|---|
| `01-run-models.ipynb` | Pokreće modele (Ollama) i čuva njihove odgovore u `results/`. |
| `02-compare-prompts.ipynb` | Poredi promptove i čuva poređenje u `comparisons/`. |
| `03-compare-models.ipynb` | Poredi modele sa izabranim promptom i prikazuje njihove greške. |

Notebookovi 02 i 03 čitaju sačuvane odgovore, pa se zbog izmene ocenjivanja modeli nikada ne pokreću
ponovo. Kod je u [`shared/extraction/`](../../shared/extraction/README.sr.md), svi tekstovi su u
[`cases-for-review.md`](cases-for-review.md), a poreklo i svaka izmena podataka zabeleženi su u
`datasets/dataset-manifest.json`.
