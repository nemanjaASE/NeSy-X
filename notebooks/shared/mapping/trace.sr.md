# Trace semantičkog mapiranja u pipeline-u

[English](trace.md) | **Srpski**

Notebook `pipeline/execution/02-semantic-mapping.ipynb` koristi
`matching.map_findings` za rangiranje i `trace.py` za podatke
o poreklu rezultata. Posle promene modula restartuj kernel i pokreni notebook
od početka. Pravilo ostaje: prihvati top-1 ako je cosine similarity najmanje
ručno zadati prag: 0.90 za prisutne i 0.95 za poricane nalaze. Top-k i margin ne utiču na prihvatanje.

## Slučaj

`case_id` i `original_input` dolaze iz `extracted_symptoms.json`, koji čuva notebook 01.
`extraction` beleži putanju tog fajla i njegov SHA-256.

## Kandidati i odluka

`map_findings(..., top_k=5)` čuva do pet različitih URI-ja i kada je nalaz
odbačen. Svaki kandidat ima `rank`, `uri`, `label` i nezaokruženu `similarity`.
Jednake sličnosti zadržavaju redosled kataloga, kao prethodni `argmax`.
Pipeline učitava katalog poređan po URI-ju.

`mapping_margin` je sličnost prvog minus sličnost drugog sačuvanog kandidata.
Ako su sačuvana manje od dva kandidata, vrednost je `null`; to važi i za
izričito podešavanje `top_k=1`. Margin nije verovatnoća tačnosti, a top-k nije
skup sa garantovanom statističkom pokrivenošću. Njihovu korisnost tek merimo.

Funkcija mapiranja zajedno vraća `decision` (`accepted` ili `abstained`),
`decision_reason`, `is_match` i `applied_threshold`. Notebook ih ne prepisuje.
Uzdržavanje ostavlja nalaz nerešenim; ne pretvara ga
u odsutan simptom. Ovde nema kriterijuma sa cenom greške, automatskog rešavanja konflikata
ili sistema koji stvarno šalje nalaze ljudskom pregledniku.

## Poreklo praga i encodera

`decision_policy` čuva identifikator pravila, skor, operator i prag
za svaki polaritet. Izvor je `manual_reference`. Identifikator benchmark run-a
i putanja/hash fajla za izbor praga su `null`, jer prag nije preuzet iz
benchmarka.

`manual_threshold_policy(threshold)` i `map_findings(..., threshold=...)`
prihvataju konačan broj u opsegu [-1, 1] ili rečnik sa tačno dva ključa:
`present` i `absent`. Zajednička funkcija `resolve_thresholds` proverava sve
vrednosti. Logičke vrednosti, tekst, NaN, beskonačnosti, pragovi van opsega i
nepotpuni rečnici izazivaju ValueError. Provera važi i kada je ulaz prazan.

- Jedan broj važi za sve nalaze. Postojeći benchmark pozivi bez polja `kind`
  nastavljaju da rade.
- Rečnik pragova zahteva `kind="present"` ili `kind="absent"` u svakom nalazu.
  Isti izabrani prag koristi se za odluku i zapis `applied_threshold`.
- `polarity_mode` je `shared_threshold` kada su pragovi jednaki, odnosno
  `polarity_specific_thresholds` kada se razlikuju.

Na primer, za pragove `{ "present": 0.90, "absent": 0.95 }` skor 0.93 se
prihvata za present, a za absent dovodi do uzdržavanja. Jednakost sa pragom
se prihvata. Ovo ilustruje računanje, a ne istraživački opravdan izbor pragova.
Notebook koristi ta dva praga. Menjaj konfiguraciju i ponovo pokreni
ćelije; nemoj ručno prepisivati odluke u trace-u ili već napravljeni policy.

`input_encoder` beleži model, traženu reviziju, argumente kodiranja, aktivni
tekstualni prefiks/prompt, maksimalnu dužinu, tipove modula, dostupna pooling
podešavanja i verzije biblioteka. Otkriveni commit osnovnog modela ne dokazuje
reviziju svih modula. Notebook fiksira `EMBEDDING_REVISION` na
`3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3`, isti commit koji koriste benchmark
konfiguracije `e5-large`; `EMBEDDING_REVISION=None` bi bilo zabeleženo kao
nezaključana revizija. Kada nema nalaza, model se ne učitava.

`INPUT_ENCODING={}` zadržava prethodna podrazumevana podešavanja. Ne dodaje
automatski `query: ` iz benchmark konfiguracije. Poreklo Neo4j vektora i njihova
kompatibilnost sa ulaznim encoderom ostaju neprovereni; ista dimenzija to ne dokazuje.

## Filter kataloga kandidata

Svi `Symptom` čvorovi se učitavaju i proveravaju, a zatim se pre rangiranja
isključuju koncepti čija oznaka ispunjava pravilo
`label.strip().casefold().startswith('obsolete ')`. Pravilo implementira
`semantic_mapping.is_obsolete_label` i isto je kao pravilo zapisano u benchmark
fajlu `dataset-manifest.json`. Zastareli čvorovi u grafu nemaju `RO_0002452`
veze ka bolestima niti uvezen zamenski koncept, pa mapiranje na njih ne bi
uticalo na rasuđivanje. Koristi se prefiks oznake jer formalna oznaka
`owl:deprecated` ne postoji u Neo4j.

`ontology.source.candidate_filter` beleži `rule`, `loaded_count`,
`excluded_count`, `retained_count` i `excluded_uris_sha256`: SHA-256 kompaktnog
JSON niza (separatori `(',', ':')`) isključenih URI-ja poređanih rastuće.
Hash-evi kataloga i indeksa ispod opisuju **zadržane** kandidate.

## Identitet kataloga i vektora

- `catalogue_sha256` identifikuje URI/label parove poređane po URI-ju.
- `index_sha256` identifikuje URI/label parove u učitanom redosledu i matricu
  vektora zapisanu kao little-endian float64 u redosledu C.

Tačan format bajtova opisan je u [engleskom uputstvu](trace.md).
Promena redosleda usklađenih redova menja hash indeksa, ali ne kataloga.
Promena vektora menja hash indeksa; promena URI-ja ili oznake menja oba.
Hash ne obuhvata bolesti, relacije i težine celog grafa i ne čuva kopiju podataka.
Ovo nisu isti hash-evi kao benchmark hash tačnih bajtova JSON fajla; direktno
se porede samo identiteti izračunati istim definisanim postupkom.

## Izlazni fajlovi

`mapping_trace.json` ima šemu `semantic-mapping-trace-v2`, nove blokove
`decision_policy`, `ontology`, `input_encoder` i `retrieval`, i prethodna
polja za ulaz, mapiranja, prag, model, brojače i konflikte. Hash-evi
implementacije opisuju fajlove zajedničkog koda na disku u trenutku izvoza.
Kompatibilno polje `threshold` sadrži broj samo kada su oba praga jednaka;
ako se razlikuju, sadrži `null`. Za takav run čitaj `decision_policy.thresholds`
ili `applied_threshold` konkretnog nalaza. Operator ostaje `>=`.

`matched_symptoms.json` ima šemu `matched-symptoms-v2`. Prethodne liste
oznaka `present_symptoms` i `absent_symptoms` ostaju. Dodatne liste
`present_concepts` i `absent_concepts` čuvaju parove URI/label.
Notebook 03 i dalje koristi oznake, pa provera duplih oznaka ostaje aktivna.
Prelazak na URI-je zahteva usklađenu izmenu notebooka 03 i Cypher upita.

Svaki izvoz dobija novi `case_id`. `mapping_sha256` povezuje ulaz rasuđivača
sa tačnim bajtovima trace-a. Fiksni izlazni fajlovi se prepisuju pri novom izvozu;
oni nisu istorijska arhiva. Sama izmena izvornog koda ne menja postojeće rezultate.

Notebook 01 sada čuva kandidate i marginu u šemi 3.1 i ocenjuje politike izbora praga;
pogledaj [protokol](benchmark/threshold-policies.sr.md). Stari izvozi šeme 3.0 ostaju top-1
rezultati i ne mogu dati nedostajući top-2. Skup izraza nema polaritet, a
benchmark ne menja automatski prag ovog pipeline-a.

## Provere bez mreže

Iz foldera `notebooks`, u njegovom Python okruženju:

```text
python -m unittest discover -s shared/tests -t . -p test_matching_and_trace.py -v
```

Provere koriste kontrolisane vektore i simulirane model/Neo4j adaptere.
Pokrivaju rangiranje, izjednačenja, različite pragove po polaritetu, jednakost
sa pragom, kompatibilnost benchmark poziva, neispravne pragove, hash-eve i izvoz notebooka.
One ne potvrđuju kompatibilnost žive Neo4j instance niti kliničku tačnost.
