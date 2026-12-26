# Shared code

**English** | [Srpski](README.sr.md)

The code used by the notebooks. Notebooks contain only settings, calls to this code and short explanations.

| Folder or file | What it does | Pipeline notebook |
|---|---|---|
| [`extraction/`](extraction/README.md) | Finds symptoms in the text with a language model | 01 |
| [`mapping/`](mapping/README.md) | Links symptoms to the ontology | 02 |
| [`inference/`](inference/README.md) | Ranks the diseases | 03 |
| [`uqm/`](uqm/README.md) | Decides how far the result can be trusted | 04 |
| [`explanation/`](explanation/README.md) | Explains the result with a language model | 05 |
| [`presentation/`](presentation/README.md) | Common look of tables and cards | all |
| `paths.py`, `files.py`, `ollama.py` | Project folders, saved files, local language models | all |
| `tests/` | Tests, one folder per stage | – |

Every stage folder also has `report.py` (tables shown in the notebook) and `benchmark/` (code of its benchmark).

## Rules for new code

- A later stage may use an earlier one, never the reverse. A benchmark uses its stage, never the reverse.
- Calculations do not read files, models or the database; separate modules do that.
- `report.py` only shows values and does not change them.
- Public names are listed in `__init__.py`; internal ones start with `_`.

## Tests

Run from the `notebooks` folder. The database and the models are not needed.

```bash
uv run python -m unittest discover -s shared/tests -t .
```

After changing this code, restart the kernel of open notebooks.
