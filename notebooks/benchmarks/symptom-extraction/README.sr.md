# Benchmark izdvajanja simptoma

[English](README.md) | **Srpski** · [Nazad na benchmarkove](../README.sr.md)

**Pitanje:** koji jezički model i koji prompt najbolje nalaze simptome koje pacijent ima i one koje poriče?

**Primer:** *„My son has a cough. I have a fever, but my back doesn't hurt.“* Tačan odgovor je: temperatura prisutna,
bol u leđima poreknut. Kašalj ima neko drugi.

## Rezultat

**Promptovi**, prosek pet modela ([detalji](comparisons/selection/20261225T083209Z-28b40fd7/prompt-comparison.md))

| Prompt | Pravila | Primeri | F1 |
|---|---|---:|---:|
| **`extended-12`** | Iz teze, uz „samo pacijent, samo sada“ | 12 | **0,911** |
| `revised-10` | Prerađena | 10 | 0,902 |
| `thesis-10` | Iz teze | 10 | 0,891 |
| `thesis-0` | Iz teze | 0 | 0,887 |
| `revised-0` | Prerađena | 0 | 0,887 |

**Modeli**, sa promptom `extended-12` ([detalji](comparisons/selection/20261225T083215Z-1e22d932/comparison.md))

| Model | F1 (95% interval) | Pomešano prisutno i poreknuto | U odnosu na prvi |
|---|---|---:|---|
| **Gemma 4 12B** | **0,935** (0,908–0,960) | 0 | – |
| Qwen 3.5 9B | 0,928 (0,905–0,948) | 1 | Nema jasne razlike |
| Ministral 3 14B | 0,917 (0,885–0,945) | 1 | Nema jasne razlike |
| MedGemma 2 E4B | 0,903 (0,866–0,936) | 0 | Jasno niži |
| Granite 4.1 8B | 0,875 (0,836–0,909) | 1 | Jasno niži |

F1 je 1 kada su svi simptomi nađeni i ništa nije dodato. **Koristi se Gemma 4 12B sa promptom `extended-12`**: ima
najviši F1 i nijednom nije pomešala prisutne i poreknute simptome.

**Konačan rezultat još nedostaje.** Osoba sa medicinskim znanjem prvo pregleda 100 završnih tekstova
([formular](expert-review-form.xlsx)). Zatim se izabrani model na njima pokreće jednom.

## Kako je testirano

| Tekstovi | Broj | Čemu služe |
|---|---:|---|
| Skup za izbor modela | 160 | Izbor prompta i modela |
| Skup za završnu proveru | 100 | Konačan rezultat, pokreće se jednom |

- 93 od 160 tekstova potiču iz master teze, gde ih je pisao jezički model pod nadzorom autora. Ostale je napisao AI
  asistent koji nije među poređenim modelima.
- Očekivani simptomi su nazivi iz ontologije simptoma, dodeljeni po [pisanim pravilima](labelling-rules.sr.md).
  Prihvataju se i drugi tačni izrazi.
- Svi modeli imaju ista podešavanja. Razlika je jasna samo ako njen interval od 95% ne sadrži nulu.

## Notebookovi

| Notebook | Šta radi |
|---|---|
| `01-run-models` | Pokreće modele i čuva odgovore u `results/`. |
| `02-compare-prompts` | Poredi promptove. |
| `03-compare-models` | Poredi modele sa izabranim promptom. |

Svi tekstovi su u fajlu [`cases-for-review.md`](cases-for-review.md).

## Ograničenja

- Tekstovi su sintetički i na engleskom, a ne od stvarnih pacijenata.
- Dodato pravilo u promptu i spisak prihvaćenih izraza napisani su posle uvida u greške na 160 tekstova, pa rezultati
  na njima mogu biti previše dobri. Zato je završni skup odvojen.
- Rezultati nisu uporedivi sa [testom iz teze](../../../docs/nlp-test.md).
