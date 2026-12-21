# Paket benchmarka semantičkog mapiranja

[English](README.md) | **Srpski**

Notebookovi [benchmarka semantičkog mapiranja](../../../benchmarks/semantic-mapping/README.sr.md)
koriste javni interfejs ovog paketa:

```python
from shared.mapping import benchmark as bench
from shared.mapping.benchmark import comparison_report, diagnostics, report, selective, threshold_report
```

Paket `__init__.py` izlaže javni interfejs. Opšte funkcije za JSON, otiske i
identifikatore pokretanja dolaze iz `shared/files.py` i ponovo se izvoze za notebookove.

| Modul | Odgovornost |
|---|---|
| `__init__.py` | Javni interfejs za notebookove |
| `types.py` | Tipovi rečnika za konfiguracije, primere, predikcije i metrike |
| `protocol.py` | Grupe, statusi anotacije, kriterijum izbora praga i napomene `NOTES` |
| `inputs.py` | Provera konfiguracije i podataka, otisci implementacije |
| `models.py` | Učitavanje modela, kodiranje kataloga i predikcije |
| `metrics.py` | Računanje tačnosti prema referencama i metrika prihvatanja |
| `thresholds.py` | Grupisana podela skupa i izbor praga na development delu |
| `runs.py` | Provera, pronalaženje i poređenje sačuvanih eksperimenata |
| `exports.py` | Metapodaci, Markdown izveštaji i čuvanje rezultata |
| `../matching.py` | Priprema teksta, provera vektora i kosinusno mapiranje |
| `threshold_report.py` | Priprema izveštaja o pragovima koristeći zajednički paket za prikaz |
| `diagnostics.py` | Opisna analiza prihvatanja i grešaka, sa grafikonima |
| `comparison_report.py` | Tabele, grafikoni i prikaz poređenja |

## Pravila evaluacije

- Tačan kandidat ima isti URI kao očekivani odgovor. Mapiranje se prihvata kada je
  `similarity >= threshold`. Prihvatanje i tačnost su odvojene odluke.
- Top-1 accuracy ne zavisi od praga. Correct mapping recall zahteva tačan kandidat
  i prihvatanje. U zbirnom accepted precision imenilac uključuje i pogrešno
  prihvaćene primere za koje se očekivalo odbacivanje.
- Nedefinisane mere imaju vrednost `None` u Pythonu, odnosno `null` u JSON-u.
- Primeri su povezani zajedničkim referentnim URI-jem ili istim normalizovanim
  tekstom. Povezane komponente ostaju zajedno pri development/test podeli; EXACT i
  primeri koji čekaju pregled su kontrole. Udeo development dela odnosi se na
  komponente, a ne na pojedinačne primere.
- Pri izboru praga SYNONYM, PARAPHRASE, TYPO i NO_MATCH imaju jednaku težinu u
  prosečnoj tačnosti odluke. Izjednačenja se rešavaju zbirnim accepted precision,
  pa višim pragom. Rezultati test dela ne učestvuju u izboru praga.
- Skorovi nisu kalibrisane verovatnoće. Već pregledan sintetički skup izveden iz
  ontologije služi za eksplorativnu evaluaciju, a ne kliničku validaciju.

## Izmene i ponovno pokretanje

Menjaj modul odgovoran za konkretnu funkciju. Na primer, tekst napomena sada se menja
u `protocol.NOTES`. Docstringovi opisuju ulaze, izlaze, izuzetke i posledice
poziva pojedinačnih funkcija.

Posle izmene implementacionih modula restartuj kernel notebooka. Ponovno učitavanje
samo paketa ne osvežava njegove module koje je Python već učitao.
Notebookovi za izbor praga i poređenje mogu da koriste postojeće sačuvane predikcije;
sama reorganizacija koda ne zahteva ponovno pokretanje modela.

Oznake tipova olakšavaju razvoj; provera učitanog JSON-a i dalje se radi eksplicitno.
Transformer biblioteka se uvozi tek pri učitavanju modela, pa analiza sačuvanih
skorova ne učitava taj deo zavisnosti.

## Praćenje verzija i kompatibilnost rezultata

Novi rezultati beleže hash svih modula paketa, zajedničkih pomoćnih fajlova i modula za
semantičko mapiranje. Dijagnostički izveštaji koriste isti potpun spisak implementacionih fajlova.
Izmene izvornog koda, uključujući dokumentaciju, menjaju ove hash vrednosti.

Postojeći rezultati se ne prepisuju. Njihovi raniji hash zapisi ostaju podaci o
tadašnjem izvršavanju. Predikcije se i dalje mogu učitati kada provere skupa,
ontologije, konfiguracije i referenci uspešno prođu.

Postojeći izvozni folderi se ne prepisuju. Fajlovi se upisuju redom, pa prekid izvoza
može ostaviti delimično popunjen folder.

## Kandidati u notebooku 01 i izbor praga u notebooku 02

Novi izvozi koriste šemu 3.1. `predict_cases` sada čuva top-k kandidate, marginu
i polja odluke iz zajedničkog mapera. `score_predictions` ih zadržava, a pri
ocenjivanju na drugom pragu dosledno menja polja odluke. `build_result` zahteva
stvarnu matricu kao `onto_vectors=onto_vectors` zbog hash-a indeksa.
Opcioni `top_k` u konfiguraciji podrazumevano iznosi 5.

- `candidates.py`: validacija kandidata i Recall@k nezavisno od praga.
- `selective.py`: izbor praga uz cenu greške, empirijska ograničenja, risk–coverage i povezani izvozi.
- `mapping_report.py`: tabele mapiranja i izbora praga sa zajedničkim stilom prikaza.

Notebook 02 učitava predikcije sačuvane u notebooku 01 i poredi fiksni prag, legacy c=0, izbor praga uz cenu greške i prag sa empirijskim
ograničenjima. Svi izbori koriste samo development deo. [Protokol izbora praga](threshold-policies.sr.md)
objašnjava formule, pretpostavke, ograničenja, pokretanje i izvore. c=2 je
istraživačka pretpostavka; nedostupne metrike i neizvodljivi uslovi se prikazuju.

Raniji opis izbora prema macro decision accuracy odnosi se na legacy postupak
u notebooku 02. Notebookovi 02/03 i dalje čitaju šemu 3.0 i novu 3.1.
Stari top-1 skorovi dovoljni su za analizu pragova; kandidati i margina zahtevaju novo
mapiranje. Postojeći rezultati, podaci, podela i pipeline prag se ne prepisuju.

`comparison.py` proverava izvoze politika i računa poređenje modela na zajedničkim primerima. `runs.compare_runs` je javni ulaz. Notebook 03 bira imenovanu sačuvanu politiku i ne traži nove pragove.
