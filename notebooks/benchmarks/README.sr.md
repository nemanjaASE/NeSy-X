# Benchmarkovi

[English](README.md) | **Srpski**

Svaki korak pipeline-a testira se posebno, na mnogo slučajeva.

| Benchmark | Pitanje | Pipeline notebook |
|---|---|---|
| [Izdvajanje simptoma](symptom-extraction/README.sr.md) | Koji jezički model i prompt najbolje nalaze simptome? | 01 |
| [Semantičko mapiranje](semantic-mapping/README.sr.md) | Koji model najbolje povezuje simptome sa ontologijom? | 02 |
| [Zaključivanje o bolestima](disease-inference/README.sr.md) | Da li je prava bolest na prvom mestu? | 03 |
| [UQM](uqm/README.sr.md) | Kada je rezultat označen kao Reliable, da li je tačan? | 04 |
| [Objašnjenja](explanation/README.sr.md) | Koji jezički model verno prenosi rezultat UQM-a? | 05 |

Svaki README počinje pitanjem i prikazuje rezultat. Sve tabele su u folderima `results/` i `comparisons/`.
Kod je u folderu [`shared/`](../shared/README.sr.md).
