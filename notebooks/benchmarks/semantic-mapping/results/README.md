# Mapping results

**English** | [Srpski](README.sr.md) · [Back to semantic mapping](../README.md)

Each run has its own folder: `<configuration>/<run_id>/`.

| File or folder | Content | From notebook |
|---|---|---|
| `results.md`, `results.html` | Tables for reading | 01 |
| `semantic-mapping-results.json` | Every expression with its candidates and decision; not in git | 01 |
| `threshold-policies/` | Selected thresholds and their results | 02 |
| `threshold-diagnostics/` | Accepted and wrong mappings at every threshold | 02 |

## Main fields of the JSON file

| Field | Meaning |
|---|---|
| `mapped_symptom`, `similarity` | The most similar symptom; kept even if it was not accepted |
| `candidates`, `mapping_margin` | The best candidates and the distance between the first two |
| `decision` | Accepted or not |
| `outcome` | `CA` correct accepted, `WA` wrong accepted, `AB` nothing accepted (correct for NO_MATCH) |
| `*_sha256` | Fingerprints that show which data and settings were used |

An empty precision means that nothing was accepted, not that the result is perfect.
