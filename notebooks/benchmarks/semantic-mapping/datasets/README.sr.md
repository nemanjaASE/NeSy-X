# Skup podataka za semantičko mapiranje

[English](README.md) | **Srpski**

[Nazad na semantičko mapiranje](../README.sr.md)

`symptom-full-test.json` sadrži 4.920 zapisa. Svaki zapis sadrži jedan izraz i jedan očekivani ontološki URI ili oznaku da izraz treba odbiti. Skup proverava mapiranje izraza u koncept, a ne izdvajanje simptoma iz opisa pacijenta ili dijagnostikovanje bolesti.

## Polja

| Polje | Značenje |
|---|---|
| `id` | Stabilan identifikator primera, numerisan unutar njegove grupe; uklonjene kontrole ostavljaju namerne praznine. |
| `group` | EXACT, SYNONYM, TYPO, PARAPHRASE ili NO_MATCH. |
| `input_text` | Izraz koji se prosleđuje funkciji za mapiranje. |
| `expected_action` | `map` ili `reject`. |
| `expected_uri` | Jedan referentni URI za `map`; null za `reject`. |
| `expected_label` | Čitljiv naziv referentnog koncepta; tačnost mapiranja utvrđuje se prema URI-ju. |
| `annotation_status` | Poreklo referentne oznake, a ne odluka modela ili njegova sigurnost. |

## Grupe i poreklo referentnih oznaka

| Grupa | Broj primera | Nastanak i tumačenje |
|---|---:|---|
| EXACT | 894 | Nazivi svih zadržanih nezastarelih koncepata; kontrola pretrage. Koncepti koji predstavljaju kategorije nisu zasebno isključivani. |
| SYNONYM | 243 | Tvrdnje o tačnim sinonimima iz referentne verzije SYMP ontologije korišćene pri pripremi skupa (2024-05-17); proverava se slaganje sa tim tvrdnjama. |
| TYPO | 3.576 | Četiri sintetičke slovne varijante za svaki od 894 aktivna izvorna koncepta. |
| PARAPHRASE | 151 | Parafraze koje je pripremio asistent, sa jednim referentnim URI-jem po primeru. |
| NO_MATCH | 56 | Izrazi koje je pripremio asistent i koje, prema referentnoj oznaci, treba odbiti u odnosu na ovu ontologiju. |

EXACT koristi oznaku `ontology_label_control`, SYNONYM koristi `ontology_synonym_reference`, TYPO koristi `synthetic_target_control`, a PARAPHRASE i NO_MATCH koriste `assistant_annotated`. Trenutno nema primera koji čekaju proveru niti primera koje je čovek nezavisno pregledao. Skup ne sadrži polje za prisutnost ili odsutnost simptoma (`kind`). Slaganje sa ontologijom i otpornost na sintetičke izmene ne treba opisivati kao kliničku validaciju.

## Nastanak TYPO grupe

TYPO grupa napravljena je pomoću četiri operacije nad slovima. Benchmark sve te primere ocenjuje zajedno, kao jednu grupu.

| Operacija | Broj primera | Značenje |
|---|---:|---|
| `delete` | 894 | Brisanje jednog slova. |
| `duplicate` | 894 | Ponavljanje jednog slova. |
| `transpose` | 894 | Zamena redosleda dva susedna slova. |
| `keyboard_substitute` | 894 | Zamena jednog slova približno susednim tasterom na engleskoj QWERTY tastaturi. |

Svaki primer napravljen je jednom operacijom nad slovima. To su sintetičke izmene, a ne zabeležene greške pacijenata pri kucanju.

Povezani primeri dele ontološke koncepte. Njihove grupe treba zadržati zajedno pri definisanju budućih podela na razvojni i test deo, a ovu zavisnost treba uzeti u obzir pri proceni neizvesnosti. Retrospektivna grupisana podela opisana u nastavku ne predstavlja potpuno netaknut izdvojeni test skup.

## Fiksni ontološki katalog

`ontology-symptoms.json` sadrži 894 para URI–naziv, sortiranih prema URI-ju, izvezenih iz korisnikovog fajla `ontology_symptoms_export.json`. SHA-256 izvornog izvoza je `e269bb72bddbcd7c9642578738a6b6746a903e9fd5ddd6b12ccdadf28da25d96`. Svih 894 EXACT izraza odgovara izvornim nazivima i svaki referentni URI za mapiranje postoji u katalogu. Zajednički filter prefiksa naziva uklonio je 125 zastarelih koncepata iz prvobitnog snimka sa 1.019 koncepata. Svi modeli koriste isti preostali katalog. Dodatno filtriranje kliničkih kategorija ili porodica koncepata nije primenjeno. Embeddingi su namerno izostavljeni i svaki izabrani model ih ponovo izračunava. Ovo je snimak dostavljenog izvoza, a ne rezultat novog upita nad aktivnom bazom.

## Retrospektivna grupisana podela

`concept-split.json` povezuje raspored primera sa hash vrednošću tačnog sadržaja test skupa. Seed je 20260924, a cilj je da razvojni deo dobije 70% povezanih grupa, što ne mora biti 70% pojedinačnih zapisa. Primeri sa istim očekivanim URI-jem ili istim normalizovanim ulaznim tekstom povezuju se. Povezane grupe koje sadrže samo primere za mapiranje raspoređuju se odvojeno od grupa koje sadrže primere za odbijanje. EXACT i primeri koji čekaju proveru služe kao kontrole i ne učestvuju u izboru praga. Povezane grupe primera koji ulaze u evaluaciju ne dele se između razvojnog i test dela.

Brojevi po delovima skupa: `{"control": {"EXACT": 894}, "development": {"NO_MATCH": 39, "PARAPHRASE": 100, "SYNONYM": 165, "TYPO": 2504}, "test": {"NO_MATCH": 17, "PARAPHRASE": 51, "SYNONYM": 78, "TYPO": 1072}}`.

Podela je ponovljiva, ali retrospektivna, jer je skup podataka već pregledan. Ona ne uspostavlja potpuno netaknut izdvojeni test. Grupisanje prema URI-ju i tekstu ne zamenjuje stručnu proveru širih semantičkih grupa. Novi fajl rasporeda čuva pripadnost eksperimentalnim delovima skupa i ne vraća uklonjeni prateći TYPO fajl.

## Verzija sa aktivnim katalogom

Oznaka verzije skupa: `semantic-mapping-active-catalogue-v1`.

`dataset-manifest.json` beleži tačne otiske fajlova, brojeve primera, pravilo filtriranja i prethodni snimak. `obsolete-exclusions.json` navodi 125 uklonjenih URI-jeva i naziva sa pripadajućim EXACT identifikatorima. Uklanjanje je zasnovano na prefiksu `obsolete ` u dostavljenom snimku. Naknadna provera u Neo4j, koju je prijavio autor projekta i koja je sa Cypher upitima zapisana pod `graph_checks` u `obsolete-exclusions.json`, nije pronašla nijednu `RO_0002452` (`has_symptom`) vezu između bolesti i zastarelih `Symptom` čvorova, niti uvezeno svojstvo zamene (`term replaced by`) na pregledanim čvorovima. Mapiranje na zastareli koncept zato ne bi moglo da doprinese zaključivanju o bolesti. Formalna oznaka `owl:deprecated` ne postoji u grafu, a provera svojstva zamene obuhvatila je uzorak čvorova. Pipeline notebook `02-semantic-mapping.ipynb` primenjuje isto pravilo na kandidate koje učitava iz Neo4j.

Prethodni snimak je identifikovan otiscima fajlova pod `previous_snapshot` u `dataset-manifest.json`; njegovi fajlovi nisu deo repozitorijuma. ID-jevi i referentne oznake preostalih primera nisu menjani. Zato EXACT numeracija sadrži praznine. Razvojni deo (2.808 primera) i test deo (1.218 primera) zadržavaju prethodni raspored; broj kontrola smanjen je na 894 i promenjen je otisak skupa. Podela ostaje retrospektivna.

Promena kandidata može promeniti prvi URI, top-k i marginu i za neizmenjene ulaze, pa izvršavanja sa starim katalogom nisu uporediva sa trenutnim i ne čuvaju se.

Porodice koncepata još nisu izdvajane. NO_MATCH i dalje sadrži prvobitnih 56 primera, uključujući izraze o normalnim nalazima čiju namenu treba zasebno proveriti. Ovaj korak ne uvodi NO_MATCH-A/B/C/D, novu podelu prema semantičkim porodicama ni kliničku validaciju. Sledeći korak pripreme je pregled porodica pre izrade zasebnog scenarija sa smanjenim katalogom.
