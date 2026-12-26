# Zajednički kod za notebookove

[English](README.md) | **Srpski**

Paket `shared` sadrži kod koji koriste NeSy-X notebookovi: faze pipeline-a,
njihove benchmarkove i zajednički stil izveštaja. Notebookovi sadrže samo
podešavanja, pozive ovog paketa i objašnjenja.

## Struktura

```
shared/
├── paths.py            putanje projekta za notebookove, benchmarkove i testove
├── files.py            JSON fajlovi, otisci i identifikatori pokretanja
├── ollama.py           pristup jezičkim modelima koji rade lokalno
├── extraction/         faza 01 — izdvajanje simptoma pomoću LLM-a
│   ├── answers.py      zahtev modelu i čitanje odgovora (prompt.md)
│   └── benchmark/      benchmark izdvajanja simptoma
├── presentation/       zajednički stil izveštaja (kartice, tabele, napomene)
├── mapping/            faza 02 — semantičko mapiranje
│   ├── matching.py     priprema teksta, provera vektora, kosinusno mapiranje
│   ├── trace.py        pravilo odluke, poreklo kataloga i encoder-a
│   ├── report.py       izveštaji pipeline notebooka 02
│   └── benchmark/      benchmark semantičkog mapiranja
├── inference/          faza 03 — zaključivanje o bolestima
│   ├── scoring.py      bodovanje po IC težini, isključivanje, rangovi i izjednačenja
│   ├── graph.py        upiti ka Neo4j samo za čitanje (queries/disease-inference.cyp)
│   ├── report.py       izveštaji pipeline notebooka 03
│   └── benchmark/      benchmark zaključivanja
├── uqm/                faza 04 — procena nesigurnosti
│   ├── policy.py …     pravila, provere, osetljivost, pitanja, procena
│   ├── report.py       izveštaji pipeline notebooka 04
│   └── benchmark/      UQM benchmark
├── explanation/        faza 05 — objašnjenje pomoću LLM-a
│   ├── brief.py …      podaci za LLM, prompt, pisanje, provere, klijent
│   ├── report.py       izveštaji pipeline notebooka 05
│   └── benchmark/      benchmark za objašnjenja
└── tests/              testovi, po jedan folder za svaku fazu
```

Svaki paket faze ima isti oblik: logiku faze, `report.py` za njen pipeline
notebook i `benchmark/` za njen benchmark. Svaka faza opisuje svoje module u
sopstvenom README-u: [izdvajanje](extraction/README.sr.md), [mapiranje](mapping/README.sr.md),
[zaključivanje](inference/README.sr.md), [UQM](uqm/README.sr.md),
[objašnjenje](explanation/README.sr.md).

## Pravila

- **Zavisnosti idu u jednom smeru.** Kod faze sme da koristi `paths`, `files` i
  `presentation`; kasnija faza sme da koristi raniju (UQM koristi
  `inference.scoring`), nikada obrnuto. Benchmark zavisi od svoje faze, nikada
  obrnuto.
- **Čista logika faze.** Bodovanje, odluke mapiranja i UQM primaju i vraćaju
  rečnike. Pristup fajlovima, modelima i bazi je u `files.py`,
  `ollama.py`, `inference/graph.py`, `explanation/client.py`, funkcijama benchmarkova za učitavanje i čuvanje, i u
  notebookovima.
- **Izveštaji samo prikazuju.** Moduli `report.py` formatiraju vrednosti
  izračunate na drugom mestu i ne menjaju ih.
- **Jasni javni interfejsi.** Svaki paket navodi javna imena u `__init__.py`;
  pomoćne funkcije koje se koriste samo unutar modula počinju sa `_`. Javne
  funkcije imaju docstring sa ulazima, izlazima i greškama.
- **Jedan način pronalaženja projekta.** Svaki notebook pronalazi folder
  `notebooks` preko `shared/paths.py`, pa zatim uvozi iz `shared`:

```python
NOTEBOOKS_DIR = next(
    (candidate for root in (Path.cwd().resolve(), *Path.cwd().resolve().parents)
     for candidate in (root, root / "notebooks") if (candidate / "shared" / "paths.py").is_file()),
    None,
)
sys.path.insert(0, str(NOTEBOOKS_DIR))

from shared import paths
from shared.inference import graph, report, scoring
```

## Testovi

Pokreću se iz foldera `notebooks`:

```bash
uv run python -m unittest discover -s shared/tests -t .
```

Testovi izvršavaju i pipeline i benchmark notebookove bez mreže, sa zamenama za
Neo4j, model za embedding i LLM. Posle izmene zajedničkih modula restartuj kernel
notebooka.
