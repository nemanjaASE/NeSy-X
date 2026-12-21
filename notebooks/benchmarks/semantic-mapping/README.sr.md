# Eksperimenti sa semantičkim mapiranjem

[English](README.md) | **Srpski**

[Nazad na benchmarkove](../README.sr.md)

Benchmark koristi fiksni katalog URI-jeva i naziva simptoma. Za izabrani model ponovo izračunava embeddinge i ontoloških naziva i ulaznih izraza. Ne koristi niti prepisuje embeddinge u Neo4j bazi. Glavni pipeline ostaje odvojen od eksperimenata.

## Trenutna verzija skupa

Aktivni skup sadrži 894 nezastarela koncepta kandidata i 4.920 primera. Nastao je iz ranijeg snimka sa 1.019 koncepata i 5.045 primera uklanjanjem 125 zastarelih koncepata i njihovih EXACT kontrola; razvojna/test podela i preostali ID-jevi nisu menjani. Pogledaj [poreklo i obuhvat ove izmene](datasets/README.sr.md#verzija-sa-aktivnim-katalogom).

Veliki fajlovi rezultata (`semantic-mapping-results.json`, `threshold-policies.json`, `threshold-diagnostics.json`, `development-curve.csv` i `development-threshold-diagnostics.svg`) ne čuvaju se u gitu. Pre notebooka 03 ili UQM benchmarka ponovo pokreni notebookove 01 i 02 za svaku konfiguraciju. Izdvajanje porodica u smanjeni katalog i novi NO_MATCH podtipovi još nisu napravljeni.

## Redosled pokretanja

1. Posle izmena napravljenih izvan editora, ponovo učitaj notebookove sa diska, izaberi postojeće Python okruženje projekta i restartuj kernel.
2. U `01-mapping-benchmark.ipynb` izaberi `CONFIG_NAME` i pokreni sve ćelije. Dostupne konfiguracije su: `e5-large-baseline`, `e5-large-query`, `minilm`, `pubmedbert`, `sapbert-xlmr-cls`, `harrier-0-6b`. Notebook 01 čuva kandidate i rezultate na fiksnom pragu; ne bira optimalni prag.
3. U `02-threshold-selection.ipynb` izaberi `CONFIG_NAME`, po želji zadaj `RUN_ID`, i zabeleži `THRESHOLD_OPTIONS`. Pokreni sve ćelije za izbor praga i dijagnostiku iz sačuvanih predikcija. `RUN_ID=None` bira najnoviji rezultat podržanog formata, a zatim proverava ulaze. Model se ne učitava ponovo.
4. Ponovi korake 2–3 za ostale konfiguracije.
5. Pokreni `03-compare-models.ipynb` da dobiješ tabele za poređenje. RUN_IDS i ANALYSIS_IDS određuju konkretne izvoze, a POLICY_NAME zajedničku politiku.

Prvo pokretanje može preuzeti javno dostupne težine tačno određene revizije modela. Podešavanje `LOCAL_FILES_ONLY=True` zabranjuje preuzimanje. Za ove eksperimente nisu potrebni API kredencijali ni veza sa Neo4j bazom. Koristi se okruženje definisano u `notebooks/pyproject.toml`.

## Organizacija fajlova

- `configs/`: jedna JSON konfiguracija za svaki model i način pripreme teksta; [vodič za konfiguracije](configs/README.sr.md).
- `datasets/symptom-full-test.json`: skup izraza za aktivni katalog; pogledaj [verzije i opis skupa](datasets/README.sr.md).
- `datasets/ontology-symptoms.json`: fiksni katalog URI-jeva i naziva simptoma, napravljen iz dostavljenog izvoza ontologije.
- `datasets/concept-split.json`: ponovljiva retrospektivna podela primera na razvojni, test i kontrolni deo.
- `results/<configuration>/<run_id>/semantic-mapping-results.json`: sve predikcije i podaci o njihovom poreklu.
- `results/<configuration>/<run_id>/results.md`: čitljiv izveštaj za unapred zadati prag.
- `results/<configuration>/<run_id>/threshold-policies/<export_id>/`: politike, razvojni/test rezultati, AURC i risk–coverage analiza iz notebooka 02.
- `results/<configuration>/<run_id>/threshold-diagnostics/<export_id>/`: detaljna dijagnostika iz notebooka 02.
- `comparisons/<export_id>/`: JSON i Markdown izveštaji za poređenje; [vodič za poređenje](comparisons/README.sr.md).

Notebook 01 zapisuje šemu 3.1, koja uključuje kopiju konfiguracije, reviziju modela, digitalne otiske test skupa i ontologije, verzije izvršnog okruženja i digitalne otiske implementacije.

## Tumačenje rezultata

Top-1 accuracy ne zavisi od praga. Ista numerička vrednost praga ne mora imati isti efekat kod različitih modela. Rezultate grupa SYNONYM, PARAPHRASE, TYPO i NO_MATCH treba prikazivati odvojeno; EXACT služi kao kontrola pretrage originalnih ontoloških naziva. Notebook 02 bira pragove prema prosečnoj korisnosti četiri grupe uz cenu greške. Prosečna tačnost odluka (c=0) ostaje referentni kriterijum, a empirijska ograničenja predstavljaju zasebnu politiku. Prag se bira isključivo na razvojnim primerima. Ovaj kriterijum je eksperimentalni izbor, a ne zahtev koji utvrđuje kliničku bezbednost.

Ovaj skup podataka je već pregledan. Naknadno napravljena grupisana podela je retrospektivna i istraživačka; ona ne predstavlja potpuno netaknut test skup niti kliničku validaciju. Grupisanje povezuje primere sa istim referentnim URI-jem ili istim normalizovanim ulaznim izrazom, ali šire semantičke grupe nisu nezavisno stručno proverene. Ova ograničenja treba navesti pri izveštavanju. Za završne tvrdnje o generalizaciji potrebna je nova, nezavisno osmišljena evaluacija.

Detalje o nastanku podataka i poljima rezultata pogledaj u dokumentaciji za [skupove podataka](datasets/README.sr.md) i [rezultate](results/README.sr.md).

## Analiza prihvatanja i grešaka

Notebook 02 dodatno računa krive prihvatanja i grešaka isključivo na razvojnom delu i pravi zaseban folder `threshold-diagnostics/<export-id>/` unutar izvornog pokretanja. Posmatraj udeo prihvaćenih ulaza, broj pogrešno prihvaćenih mapiranja i stopu greške među prihvaćenima, ukupno i za svaku grupu. Pogrešno prihvatanje NO_MATCH primera prikazuje se zasebno. Kada nema prihvaćenih primera, rizik i preciznost nisu definisani.

Detaljna dijagnostika koristi glavni prag uz cenu greške izabran u notebooku 02. Njene test tabele porede taj prag sa fiksnim referentnim pragom na istim primerima. Glavni izveštaj poredi sve politike. Pregled grafikona ne predstavlja nezavisnu validaciju niti statističku kontrolu rizika. Kompletne krive dostupne su u JSON/CSV formatu, a grafikoni u PNG/SVG formatu.

## Evaluacija kandidata i izbor praga uz cenu greške

Notebook 01 čuva top-k URI kandidate i marginu, računa Recall@1/3/5 i CA/WA/AB
ishode, i beleži identitet stvarnog embedding indeksa i poreklo odluke.
Opcioni `top_k` u konfiguraciji podrazumevano iznosi 5. Fiksni rezultat sada ima
i stilizovani `results.html` izveštaj.

Notebook 02 bira prag uz cenu greške i prag uz empirijska ograničenja samo na
development delu; iste pragove primenjuje na test deo. JSON/Markdown/HTML i
PNG/SVG se čuvaju u `results/<configuration>/<run_id>/threshold-policies/<export_id>/`.
c=0 ponavlja legacy kriterijum. c=2 je eksperimentalna pretpostavka. Ciljna
preciznost je empirijski uslov, a ne garancija sigurnosti.

Pogledaj [Metod izbora praga i ograničenja](../../shared/mapping/benchmark/threshold-policies.sr.md). Izvorne šeme 3.0 i 3.1 ostaju podržane. Notebook 03 čita izvoze politika, proverava iste pretpostavke izbora praga i poredi pragove na istim test primerima. Dodaje top-k i uparene AURC rezultate na zajedničkim primerima. Stari
skorovi mogu da se koriste za analizu pragova; za nedostajuće kandidate treba novo mapiranje.
