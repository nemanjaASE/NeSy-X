# Izdvajanje simptoma (faza 01)

[English](README.md) | **Srpski**

Jezički model čita tekst pacijenta i vraća dve liste: simptome koje pacijent
navodi i simptome koje poriče.

| Fajl | Uloga |
|---|---|
| `prompts/` | Tri verzije uputstva: `thesis.md`, bez izmena, i `revised.md`, svaka sa istih deset rešenih primera i bez njih, i `extended.md`, verzija iz master rada sa još jednim pravilom i dva primera. |
| `answers.py` | Pravi zahtev i čita odgovor. Odgovor bez ispravnog JSON-a i obe liste nije upotrebljiv. |
| `extractor.py` | Šalje jedan tekst modelu, sa utvrđenim podešavanjima, i vraća simptome. Koriste ga pipeline i benchmark. |
| `report.py` | Izveštaji pipeline notebooka 01. |
| `benchmark/cases.py` | Učitava slučajeve i priznate izraze i proverava njihove otiske. |
| `benchmark/scoring.py` | Poredi izdvojene sa očekivanim simptomima, uključujući polaritet. |
| `benchmark/runs.py` | Pokreće jedan model na svim slučajevima i čuva odgovore. |
| `benchmark/comparison.py` | Ređa modele, uz bootstrap intervale i uparene razlike. |
| `benchmark/report.py` | Izveštaji benchmark notebookova. |

Modelima se pristupa preko `shared/ollama.py`. Neuspeo poziv je greška i nikada se ne
beleži kao prazan odgovor.

Kako su slučajevi napravljeni i ocenjeni opisano je u
[README-u benchmarka](../../benchmarks/symptom-extraction/README.sr.md). Pipeline
notebook 01 koristi ovaj paket, sa modelom i promptom koji su tamo izabrani.
