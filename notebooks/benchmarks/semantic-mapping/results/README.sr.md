# Rezultati mapiranja

[English](README.md) | **Srpski** · [Nazad na semantičko mapiranje](../README.sr.md)

Svako pokretanje ima svoj folder: `<konfiguracija>/<run_id>/`.

| Fajl ili folder | Sadržaj | Iz notebooka |
|---|---|---|
| `results.md`, `results.html` | Tabele za čitanje | 01 |
| `semantic-mapping-results.json` | Svaki izraz sa kandidatima i odlukom; nije u git-u | 01 |
| `threshold-policies/` | Izabrani pragovi i njihovi rezultati | 02 |
| `threshold-diagnostics/` | Prihvaćena i pogrešna mapiranja za svaki prag | 02 |

## Glavna polja JSON fajla

| Polje | Značenje |
|---|---|
| `mapped_symptom`, `similarity` | Najsličniji simptom; čuva se i kada nije prihvaćen |
| `candidates`, `mapping_margin` | Najbolji kandidati i razlika između prva dva |
| `decision` | Prihvaćeno ili ne |
| `outcome` | `CA` tačno prihvaćeno, `WA` pogrešno prihvaćeno, `AB` ništa nije prihvaćeno (tačno za NO_MATCH) |
| `*_sha256` | Otisci koji pokazuju koji su podaci i podešavanja korišćeni |

Prazna preciznost znači da ništa nije prihvaćeno, a ne da je rezultat savršen.
