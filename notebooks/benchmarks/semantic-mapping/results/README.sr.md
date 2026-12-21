# Izvozi rezultata

[English](README.md) | **Srpski**

[Nazad na semantičko mapiranje](../README.sr.md)

Nova pokretanja koriste `results/<configuration>/<run_id>/semantic-mapping-results.json` i `results.md`. Analize pragova čuvaju se unutar foldera izvornog pokretanja.

## Šema 3.1 (prethodna 3.0 ostaje čitljiva)

| Polje | Značenje |
|---|---|
| `schema_version` | Verzija strukture rezultata, a ne ocena kvaliteta modela. |
| `protocol_id` | Verzija protokola mapiranja: prvi kandidat prema cosine similarity u odnosu na fiksni katalog naziva. |
| `run_id`, `created_at` | Identifikator izvoza i vreme kreiranja u UTC, a ne trajanje izvršavanja modela. |
| `config_name`, `configuration` | Naziv foldera konfiguracije i potpuna kopija primenjenih podešavanja. |
| `configuration_sha256` | Digitalni otisak sačuvane konfiguracije. |
| `model`, `model_revision` | Repozitorijum modela i tačno određeni commit. |
| `threshold`, `threshold_operator` | Prag prihvatanja i inkluzivni operator `>=`; nisu verovatnoća. |
| `test_file`, `test_file_sha256` | Putanja test skupa i digitalni otisak njegovih tačnih bajtova. |
| `ontology_file`, `ontology_file_sha256` | Putanja fiksnog kataloga i digitalni otisak njegovih tačnih bajtova. |
| `ontology_count`, `case_count`, `counting_unit` | Broj kandidata, broj ocenjenih izraza i jedinica brojanja. |
| `runtime` | Relevantne verzije paketa, uređaj na kome se izvršava model i dimenzija embeddinga. |
| `implementation_sha256` | Digitalni otisci zajedničke implementacije navedene u manifestu pokretanja. |
| `summary`, `summary_by_annotation_status` | Izvorni brojači i sažete metrike po grupi i poreklu referentnih oznaka. |
| `matches` | Predikcije indeksirane identifikatorom test primera, sa jednim zapisom u svakoj listi. |
| `evaluation_notes` | Ograničenja tumačenja rezultata. |

Polje `id` u skupu podataka označava jedan primer, na primer EXACT_001; `run_id` označava jedan izvoz. Identifikatore primera treba porediti zajedno sa hash vrednošću skupa. Hash identifikuje sadržaj fajla, uključujući formatiranje; ne potvrđuje ispravnost referentnih oznaka. `schema_version` menja se kada se promeni struktura izlaza, a ne samo zato što je promenjen naziv fajla, model ili prag.

Polja pojedinačnog primera zadržavaju prethodno značenje: `input_symptom`, `group`, `annotation_status`, referentna polja `expected_action`/`expected_uri`/`expected_label`, predviđena polja `mapped_uri`/`mapped_symptom`, `similarity`, odluka o prihvatanju `is_match`, uključenost u ocenjivanje `evaluated`, tačnost prvog kandidata `top1_correct` i tačnost konačne odluke `decision_correct`. Izabrani kandidat čuva se i kada je odbijen. Prihvaćen odgovor ne mora biti tačan. Primeri koji čekaju proveru imaju null za tačnost i ne ulaze u metrike tačnosti. Polje `kind` se ne generiše.

## Analiza praga i poređenje

Izvozi analize praga čuvaju hash izvornog rezultata, digitalni otisak podele, izabrani prag, tačan kriterijum, kompletnu krivu rezultata na razvojnom delu i sažete rezultate za razvojni i test deo. Poređenje odbija nepodudarne digitalne otiske ulaza i zahteva istu podelu i isti kriterijum pri poređenju rezultata sa izabranim pragovima. Tabele za fiksni prag na celom skupu i tabele za prag izabran na razvojnom delu i primenjen na test deo prikazuju se odvojeno. Zaokruživanje služi samo prikazu; sačuvani i primenjeni pragovi zadržavaju punu preciznost.

Rezultati sa šemom 2.x ne sadrže podatke o poreklu fiksnog ontološkog kataloga, pa ih automatsko poređenje više modela preskače.

## Fajlovi analize prihvatanja i grešaka

`results/<configuration>/<run_id>/threshold-diagnostics/<export-id>/` sadrži:

- `threshold-diagnostics.json`: definicije, poreklo podataka, kompletne krive za razvojni deo, izabrane pragove za prikaz u tabeli i poređenja unapred određenih pravila prihvatanja.
- `development-curve.csv`: svaki ispitani prag na razvojnom delu, sa brojačima i stopama ukupno za grupe koje nisu EXACT i za svaku grupu posebno.
- `fixed-policy-comparison.csv`: izvorni fiksni prag i glavni prag uz cenu greške izabran na razvojnom delu, ocenjeni na oba dela skupa.
- `development-threshold-diagnostics.png` i `.svg`: grafikoni prihvatanja, grešaka i odnosa rizika i prihvatanja na razvojnom delu, sa zasebnim prikazom pogrešnog prihvatanja NO_MATCH primera.
- `results.md`: čitljive definicije, brojači, grafikoni, poređenje i ograničenja.

`accepted_error_rate = wrong_accepted / accepted`, pri čemu pogrešno prihvaćeni primeri obuhvataju i prihvaćene NO_MATCH primere. `acceptance_rate = accepted / cases`. Ako nema prihvaćenih primera, preciznost i rizik imaju vrednost null; to nije savršen rezultat. Za NO_MATCH greška među prihvaćenima iznosi 100% kad god postoji prihvaćen primer; stopa pogrešnog prihvatanja, nasuprot tome, deli broj prihvaćenih ukupnim brojem NO_MATCH primera. ALL_NON_EXACT obuhvata i NO_MATCH, ali u njemu i dalje dominira broj TYPO primera. EXACT i primeri koji čekaju proveru su isključeni.

Dijagnostički izveštaj notebooka 02 ima sopstvenu šemu i ne menja šeme istorijskih rezultata ni kriterijum izbora praga. Zaokruživanje prikaza ne menja primenjene pragove. Referentni pragovi za dijagnostički prikaz ne učestvuju u izboru praga; na test delu primenjuju se samo dva prethodno određena pravila. Dijagnostički referentni pragovi ne uvode dodatno ograničenje preciznosti niti statističku ili kliničku garanciju.

## Nova polja kandidata i porekla

| Polje | Značenje |
|---|---|
| `decision_policy` | Stvarni fiksni prag, operator i ručno zadati izvor iz konfiguracije; jedan prag za sve izraze, bez polariteta. |
| `retrieval` | Traženi/sačuvani k, skor, pravilo izjednačenja i definicija margine; margina ne određuje prihvatanje. |
| `ontology` | Broj koncepata, dimenzija, hash kanonskog URI/label kataloga, hash uređenog URI/label/vector indeksa i poreklo kodiranja. |
| `input_encoder` | Zabeleženi encoder, izvršna podešavanja, prompt i pooling podaci kada su dostupni. |
| `retrieval_evaluation` | Recall@k nezavisno od praga, sa brojem ocenjenih primera i nedostajućih kandidata. |
| `matches[id][0].candidates` | Rangirani različiti URI/label/similarity kandidati, čak i posle uzdržavanja. |
| `mapping_margin` | Prva minus druga sličnost; null ako je sačuvano manje od dva kandidata. |
| `applied_threshold`, `decision`, `decision_reason` | Stvarno primenjeni prag i dosledna odluka accepted/abstained. |
| `outcome` | CA, WA ili AB; null za neocenjene reference. NO_MATCH AB je tačno odbijanje. |
| `reference_rank_within_top_k` | Rang očekivanog URI-ja među sačuvanim kandidatima; null ako nije tu, ako je referenca neocenjena ili je NO_MATCH. Nije rang u celom katalogu. |

Šema 3.0 učitava se bez izmišljanja ovih polja. Za novu evaluaciju kandidata
treba ponovo izvršiti mapiranje; nova analiza sama ne može napraviti top-2.

## Izvozi analize pragova iz notebooka 02

`threshold-policies/<export_id>/` sadrži `threshold-policies.json`, `results.md`, `results.html`
i `risk-coverage.png`/`.svg`. JSON hash-evima povezuje izvorni rezultat i podelu,
a čuva pretpostavke, kriterijume, pravilo kandidata za prag, celu development
krivu korisnosti, politike, grupne/zbirne ishode i AURC podatke.

Analiza ima sopstvenu šemu 1.0 i ne menja fiksni prag izvornog rezultata.
Empirijski uslovi mogu vratiti `infeasible`, bez prećutne zamene praga.
Preciznost/rizik bez prihvaćenih primera su null. Pragovi se čuvaju u punoj
preciznosti. Pogledaj [Protokol izbora praga](../../../shared/mapping/benchmark/threshold-policies.sr.md).

## Vizuelni AURC sažetak

Izveštaj o izboru praga prikazuje par horizontalnih stubića iznad male tabele: plavo ređa
izraze po sličnosti prvog kandidata; narandžasto po razlici prvog i drugog.
Manji AURC je bolji kada se ocenjuju isti primeri. Test se prikazuje odmah,
a development se otvara klikom. Oba grafikona koriste istu skalu.
Nedostupna vrednost je jasno označena i ne prikazuje se kao nula.

HTML sadrži ugrađene slike. Markdown koristi PNG fajlove `aurc-comparison-test`
i `aurc-comparison-development`; postoje i SVG verzije za vektorski izvoz.
Risk–coverage krive ostaju dostupne za detaljnije tumačenje. Promena prikaza
ne menja JSON analize ni izračunate metrike.

Notebook 01 čuva predikcije i izveštaje na fiksnom pragu. Notebook 02 čuva analize pragova i dijagnostiku. Nova dijagnostička šema 1.1 beleži `selected_policy_name`, `selected_policy_label`, tačan `selection_criterion` i `source_analysis_sha256`, uz dodatni `results.html`. Postojeći rezultati i istorijske analize ostaju sačuvani.
