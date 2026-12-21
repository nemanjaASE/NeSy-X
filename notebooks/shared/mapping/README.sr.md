# Semantičko mapiranje (faza 02)

[English](README.md) | **Srpski**

Mapira izraze simptoma na pojmove iz ontologije kosinusnom sličnošću i beleži
svaku odluku sa poreklom. Koriste ga pipeline notebook
[`02-semantic-mapping.ipynb`](../../pipeline/execution/02-semantic-mapping.ipynb)
i [benchmark semantičkog mapiranja](../../benchmarks/semantic-mapping/README.sr.md).

| Modul | Odgovornost |
|---|---|
| `matching.py` | Priprema nalaza, provera vektora, rangiranje kandidata i pravilo prihvatanja; filter zastarelih naziva. |
| `trace.py` | Opis pravila odluke, identiteta kataloga i indeksa, i ulaznog encoder-a ([format trace-a](trace.sr.md)). |
| `report.py` | Izveštaji notebooka 02 u zajedničkom stilu prikaza. |
| `benchmark/` | Benchmark semantičkog mapiranja ([mapa modula](benchmark/README.sr.md)). |

## Izveštaji notebooka 02

| Funkcija | Na koje pitanje odgovara |
|---|---|
| `configuration_html` | Koji encoder, pravilo i putanje su podešeni? |
| `case_input_html` | Koji izrazi i polariteti su zadati? |
| `prepared_findings_html` | Šta ostaje posle leksičkog uklanjanja duplikata? |
| `ontology_html` | Koji katalog i sačuvani indeks vektora su učitani? |
| `encoder_html` | Koji ulazni encoder i priprema teksta su primećeni? |
| `candidates_html` | Šta je prvo rangirano, da li je prihvaćeno i koje su alternative? |
| `inference_html` | Koji pojmovi idu u zaključivanje i šta ostaje nerazrešeno? |
| `export_html` | Gde su sačuvana dva povezana fajla? |

Funkcije izveštaja vraćaju HTML; ne menjaju zapise, ne biraju pragove, ne
učitavaju modele, ne šalju upite bazi i ne pišu fajlove. Sličnosti i razlike se
prikazuju na šest decimala, bez promene vrednosti koje se koriste za odluke.
Crtica označava nedostupnu ili neprimenljivu vrednost.
