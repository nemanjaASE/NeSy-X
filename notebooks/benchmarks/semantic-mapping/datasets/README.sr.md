# Skup podataka za semantičko mapiranje

[English](README.md) | **Srpski** · [Nazad na semantičko mapiranje](../README.sr.md)

4.920 izraza, svaki sa simptomom sa kojim treba da se poveže, ili bez njega.

| Grupa | Slučajevi | Razvojni deo | Test deo | Odakle potiče |
|---|---:|---:|---:|---|
| EXACT | 894 | – | – | Nazivi iz ontologije; samo kontrola |
| SYNONYM | 243 | 165 | 78 | Sinonimi navedeni u ontologiji simptoma |
| TYPO | 3.576 | 2.504 | 1.072 | Svaki naziv sa četiri veštačke greške: obrisano, ponovljeno, zamenjeno ili pogrešno slovo |
| PARAPHRASE | 151 | 100 | 51 | Napisao AI asistent |
| NO_MATCH | 56 | 39 | 17 | Napisao AI asistent; treba da budu odbijeni |

## Fajlovi

| Fajl | Sadržaj |
|---|---|
| `symptom-full-test.json` | Izrazi: `input_text`, `group` i `expected_uri` (prazno za NO_MATCH) |
| `ontology-symptoms.json` | 894 simptoma koji mogu da se izaberu |
| `concept-split.json` | Koji slučaj je u razvojnom, a koji u test delu |
| `obsolete-exclusions.json` | 125 zastarelih simptoma koji su uklonjeni |
| `dataset-manifest.json` | Otisci i brojevi |
| [`llm-expressions-for-review.md`](llm-expressions-for-review.md) | 71 izraz koji čeka stručni pregled; još nije u test skupu |

## Dobro je znati

- Izrazi za isti simptom su uvek u istom delu.
- Zastareli simptomi su uklonjeni jer nisu povezani ni sa jednom bolešću. Izostavlja ih i pipeline.
- Test skup nije pregledao stručnjak, a podaci su bili pregledani pre podele.
