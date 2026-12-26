# Izdvajanje simptoma (korak 01)

[English](README.md) | **Srpski** · [Nazad na zajednički kod](../README.sr.md)

Jezički model čita tekst pacijenta i vraća dve liste: simptome koje pacijent ima i simptome koje poriče.

| Fajl | Šta radi |
|---|---|
| `prompts/` | Uputstva za model. Pipeline koristi `extended.md` sa 12 primera. |
| `answers.py` | Piše zahtev i čita odgovor |
| `extractor.py` | Šalje jedan tekst modelu |
| `report.py` | Tabele notebooka 01 |
| `benchmark/` | Kod [benchmarka](../../benchmarks/symptom-extraction/README.sr.md) |

Ako model ne odgovori ili se odgovor ne može pročitati, to se prijavljuje kao greška, a nikada kao „nema simptoma“.
