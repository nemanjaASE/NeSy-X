# Shared notebook code

**English** | [Srpski](README.sr.md)

The `shared` package holds the code used by the NeSy-X notebooks: the pipeline
stages, their benchmarks and the common report style. Notebooks contain only
configuration, calls to this package and explanations.

## Layout

```
shared/
├── paths.py            project locations used by notebooks, benchmarks and tests
├── files.py            JSON files, fingerprints and run identifiers
├── presentation/       common report style (cards, tables, notes)
├── mapping/            stage 02 — semantic mapping
│   ├── matching.py     text preparation, vector validation, cosine mapping
│   ├── trace.py        decision policy, catalogue and encoder provenance
│   ├── report.py       reports of pipeline notebook 02
│   └── benchmark/      semantic-mapping benchmark
├── inference/          stage 03 — disease inference
│   ├── scoring.py      IC-weighted scoring, exclusion, ranks and ties
│   ├── graph.py        read-only Neo4j queries (queries/disease-inference.cyp)
│   ├── report.py       reports of pipeline notebook 03
│   └── benchmark/      disease-inference benchmark
├── uqm/                stage 04 — uncertainty quantification
│   ├── policy.py …     rules, checks, sensitivity, follow-up, assessment
│   ├── report.py       reports of pipeline notebook 04
│   └── benchmark/      UQM benchmark
└── tests/              unit tests, one folder per stage
```

Every stage package has the same shape: the domain logic, `report.py` for its
pipeline notebook and `benchmark/` for its benchmark. Each stage documents its
modules in its own README: [mapping](mapping/README.md),
[inference](inference/README.md), [UQM](uqm/README.md).

## Conventions

- **Dependencies point one way.** Stage code may use `paths`, `files` and
  `presentation`; a later stage may use an earlier one (the UQM uses
  `inference.scoring`), never the reverse. A benchmark depends on its stage,
  never the other way round.
- **Pure domain logic.** Scoring, mapping decisions and the UQM take
  dictionaries and return dictionaries. File, model and database access stays in
  `files.py`, `inference/graph.py`, the benchmark loading and saving functions,
  and the notebooks.
- **Reports only present.** `report.py` modules format values computed elsewhere;
  they do not change them.
- **Explicit public interfaces.** Each package lists its public names in
  `__init__.py`; helpers used only inside a module start with `_`. Public
  functions have docstrings describing inputs, outputs and errors.
- **One way to find the project.** Every notebook locates the `notebooks`
  directory through `shared/paths.py` and then imports from `shared`:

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

## Tests

Run from the `notebooks` directory:

```bash
uv run python -m unittest discover -s shared/tests -t .
```

The tests also execute the pipeline and benchmark notebooks offline, with test
doubles for Neo4j and the embedding model. Restart notebook kernels after
changing shared modules.
