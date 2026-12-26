# Objašnjenje (korak 05)

[English](README.md) | **Srpski** · [Nazad na zajednički kod](../README.sr.md)

Jezički model piše rezultat [UQM-a](../uqm/README.sr.md) običnim rečima. On piše samo tekst: bolest dolazi iz koraka 03,
a status, razlozi za sumnju i pitanja iz koraka 04.

| Fajl | Šta radi |
|---|---|
| `brief.py` | Priprema ono što model dobija, bez skorova i pragova |
| `prompt.md` | Uputstva za model (`explanation-prompt-v4`) |
| `generation.py` | Traži tekst i vraća ga na ispravku ako provera ne prođe |
| `checks.py` | Proverava tekst |
| `client.py` | Povezuje se sa lokalnim (Ollama) ili cloud (Groq) modelom |
| `report.py` | Tabele notebooka 05 |
| `benchmark/` | Kod [benchmarka](../../benchmarks/explanation/README.sr.md); `python -m shared.explanation.benchmark.build` pravi njegove slučajeve |

Tekst koji ne prođe ni posle poslednjeg pokušaja čuva se sa `passed: false` i ne sme da se koristi.

Provere porede imena i obavezne delove. Ne dokazuju da je svaka rečenica tačna.
