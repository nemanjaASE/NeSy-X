# Objašnjenje (faza 05)

[English](README.md) | **Srpski**

Pretvara zaključke [UQM-a](../uqm/README.sr.md) u razumljiv tekst za lekara pomoću
velikog jezičkog modela (LLM). Koristi ga pipeline notebook
[`05-xai-llm.ipynb`](../../pipeline/execution/05-xai-llm.ipynb).

| Modul | Uloga |
|---|---|
| `brief.py` | Šta se kaže LLM-u: rezultat UQM-a i simptomi bolesti koje on navodi. |
| `prompt.md` | Sistemski prompt (`explanation-prompt-v4`). Verzije 1–3 su u `pipeline/execution/tests/xai-llm-test/prompts`. |
| `generation.py` | Poziva LLM, vraća mu greške i pravi dokument koji se čuva. |
| `checks.py` | Poredi tekst sa podacima koje je LLM dobio. |
| `client.py` | Pristup lokalnom (Ollama) ili cloud (Groq) modelu. |
| `report.py` | Izveštaji notebooka 05. |
| `benchmark/` | Benchmark za objašnjenja: pravljenje slučajeva, pokretanje, ocenjivanje, poređenje i izveštaji. |

## Ko o čemu odlučuje

| Deo | Izvor |
|---|---|
| Bolest, alternative, isključenja | Zaključivanje (faza 03) |
| Status, razlozi za sumnju, pitanja | UQM (faza 04) |
| Tekst | LLM |

U `explanation.json` sve osim polja `text` prepisuje kod. LLM ne dobija rezultate
bodovanja, sličnosti, pragove ni ozbiljnost razloga. Razloge dobija kao gotove
rečenice u kojima piše šta je pacijent rekao, a kako je sistem to shvatio.

## Provere

Tekst prolazi kada ima svih pet delova; kada pominje status, vodeću bolest, svaku
isključenu bolest i prvo pitanje; kada ne pominje nijednu drugu bolest ni simptom
sa liste; kada mogući nesporazum nije ispričan u obrnutom smeru; i kada nema rezultata
bodovanja, ocena važnosti ni internih naziva. Ako provera ne
prođe, LLM dobija razlog i piše ponovo. Tekst koji ni tada ne prođe čuva se sa
spiskom grešaka i `passed: false`; kod ga ne popravlja i ne zamenjuje.

## Ograničenja

- Provere porede nazive i obavezne delove. Ne dokazuju da je svaka rečenica tačna:
  pogrešna tvrdnja o ispravnom simptomu može da prođe.
- Strane bolesti se prepoznaju samo ako se nalaze u rezultatu zaključivanja.
- Da li tekst verno prenosi zaključke UQM-a meri
  [benchmark za objašnjenja](../../benchmarks/explanation/README.sr.md).
