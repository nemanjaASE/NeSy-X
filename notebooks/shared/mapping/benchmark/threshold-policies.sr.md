# Izbor praga uz cenu greške i uzdržavanje

[English](threshold-policies.md) | **Srpski**

## Na koje pitanje odgovaramo?

Može li sistem da propusti manje pogrešnih mapiranja ako mu dozvolimo da se
uzdrži, i koliko tačnih mapiranja tada gubimo? To proverava
`02-threshold-selection.ipynb`, na postojećem skupu i sačuvanoj podeli.
Prag u glavnom pipeline-u time se ne menja.

Ovo je **retrospektivna, eksplorativna evaluacija**: već smo gledali anotacije,
ranije rezultate i moguće troškove greške. Merimo slaganje sa očekivanim URI-jem,
ne kliničku tačnost. Podela povezuje iste referentne URI-je i identične
normalizovane izraze; šire semantičke porodice nisu nezavisno proverene.
EXACT i primeri bez konačne anotacije ne učestvuju u izboru praga.

## Šta se čuva iz semantic mapping-a?

Benchmark koristi istu funkciju `map_findings` kao pipeline notebook 02.
Podrazumevano čuva pet kandidata sa različitim URI-jima, oznakama, rangovima i
cosine sličnostima. Opcioni `top_k` u konfiguraciji modela menja taj broj.
Kod jednakih sličnosti zadržava se redosled učitanog kataloga; benchmark katalog
učitava sortiran po URI-ju.

`mapping_margin = similarity_1 - similarity_2`. Ako su sačuvana manje od dva
kandidata, margina je `null`. Kandidati se čuvaju i kada sistem odbije mapiranje.
Margina i niže rangirani kandidati ne učestvuju u odluci o prihvatanju.

Recall@1/3/5 pita: „Da li je očekivani URI među prvih k kandidata?” Prag se ovde
ne koristi. U imenilac ulaze samo anotirani primeri za mapiranje. Ako katalog
ima manje od k koncepata, proverava se ceo katalog. Ako nisu sačuvani dovoljni
kandidati, rezultat za taj primer i k je nedostupan, a ne netačan.
Recall@1 jednak je top-1 accuracy kada se računaju na istim primerima.

Skup izraza nema oznake `present`/`absent`. Ne dodajemo izmišljeni polaritet;
jedan prag važi za sve izraze. Različiti pragovi po polaritetu traže drugu evaluaciju.

## Ishodi, formule i pitanja

| Oznaka | Značenje | NO_MATCH |
|---|---|---|
| CA | Prihvaćen tačan URI | Ne postoji |
| WA | Prihvaćen pogrešan URI | Bilo koje prihvatanje |
| AB | Sistem se uzdržao | Tačno odbijanje |

Za anotirane primere važi `N = CA + WA + AB`.

- **Coverage** = `(CA + WA) / N`: koliki deo primera automatski prihvatamo?
- **Accepted precision** = `CA / (CA + WA)`: koliko prihvaćenih je tačno?
- **Risk** = `WA / (CA + WA)`: koliko prihvaćenih je pogrešno?
- **Correct mapping recall** = `CA / N`: koliko svih očekivanih mapiranja smo tačno prihvatili?
- **NO_MATCH false acceptance** = `WA / N`: koliko primera koje treba odbiti ipak prolazi?

Kada nema prihvaćenih primera, precision i risk su nedefinisani (`null`/crtica),
a ne savršeni. Top-1 accuracy proverava samo prvog kandidata, nezavisno od praga.
CA/WA/AB dopunjuju postojeće metrike. U zbirnim, pooled metrikama svaki primer
ima istu težinu, pa velika TYPO grupa snažno utiče na rezultat.

## Kako se bira prag uz cenu greške?

Za svaku od tri grupe za mapiranje računa
`U_g = (CA_g - c * WA_g) / N_g`.
Za NO_MATCH računa `U_g = (AB_g - c * WA_g) / N_g`.

Zatim uzima prosek četiri grupna rezultata. To je **macro utility**: svaka grupa
ima težinu 1/4, bez obzira na broj primera. Bira prag sa najvećom vrednošću
isključivo na development delu. Kod izjednačenja prednost imaju veća pooled
preciznost prihvaćenih, pa viši prag. Nedefinisana preciznost ima poslednji prioritet.

Glavna eksperimentalna pretpostavka je `c=2`: pogrešno prihvatanje nosi -2,
tačno prihvatanje +1, a uzdržavanje 0. Za NO_MATCH tačno uzdržavanje nosi +1.
Prikazuje se i osetljivost za `c in {0,1,2,4,9}`. Troškovi nisu klinički potvrđeni;
ne biramo naknadno samo onaj koji najbolje izgleda na test delu.
`c=0` daje isti kriterijum i izbor kao prethodni, legacy postupak.

Pravilo prihvatanja je `similarity >= threshold`. Ispituju se -1, 1 i prvi
reprezentabilni broj iznad svake development sličnosti, unutar [-1,1]. Zato prag
može imati mnogo decimala. Zaokruživanje u prikazu ne menja odluku.
Ova porodica pragova ne može odbiti sličnost tačno 1; zadržana je radi poređenja
sa postojećim postupkom.

Izabrani pragovi se bez promene primenjuju na test deo. I fiksni prag se ocenjuje
na istim delovima, pa se politike porede na istim primerima. Rezultat fiksnog
praga na celom skupu nije direktno porediv sa rezultatom izbora praga samo na test delu.

Formula `p > c/(1+c)` važila bi za pozitivnu očekivanu korisnost prihvatanja
kada bi p bila kalibrisana verovatnoća tačnog mapiranja uz nagrade +1/0/-c.
Cosine i margina nisu takve verovatnoće: `c=9` ne garantuje 90% preciznosti.

## Dodatni izbor sa empirijskim ograničenjima

Biramo prag sa najvećim pooled development coverage koji istovremeno ima:

- najmanje 95% accepted precision u **svakoj** grupi SYNONYM/PARAPHRASE/TYPO;
- najviše 5% false acceptance u NO_MATCH;
- najmanje 20 prihvaćenih primera u **svakoj** grupi za mapiranje.

Kod izjednačenja prednost imaju pooled preciznost, pa viši prag. Parametri su
vidljivi u `THRESHOLD_OPTIONS`; to su istraživačke pretpostavke, ne klinički zahtevi.
Minimum od 20 sprečava zaključak zasnovan na samo jednom prihvaćenom primeru,
ali nije statistička garancija. Ako nijedan prag ne ispunjava sve uslove,
dobija se `infeasible`, bez zamenskog praga. To ne znači da je sistem „95% siguran”.

## Krive rizika i pokrivenosti

Odvojeno sortiramo primere po cosine sličnosti i margini, od većih ka manjim.
Svi primeri sa istom vrednošću ulaze zajedno. Posle bloka i dobijamo coverage
C_i i risk R_i. Koristimo eksplicitno definisanu površinu
`AURC = sum_i (C_i - C_(i-1)) * R_i` — stepenasti zbir sa desnim krajem intervala.
Rizik bez prihvaćenih primera nije poznata nula.

SYNONYM, PARAPHRASE i TYPO se prikazuju zasebno. ALL_NON_EXACT uključuje i
NO_MATCH, gde svako prihvatanje predstavlja grešku. Samostalni NO_MATCH AURC
nema korisnu interpretaciju jer mu je risk uvek 1 kada nešto prihvati.
Nedostajuće margine se isključuju uz prikazan broj takvih primera. Signale treba
porediti na istim dostupnim primerima. AURC je dopunski opis redosleda pouzdanosti,
ne dokaz kalibracije, kliničke validnosti ili dovoljan kriterijum za najbolji model.

## Kako pokrenuti i gde se čuva?

1. Pokreni notebook 01 sa izabranom konfiguracijom modela i sačuvaj rezultat.
2. Otvori notebook 02 u novom kernelu. Podesi `CONFIG_NAME` i po želji `RUN_ID`.
3. Zabeleži `THRESHOLD_OPTIONS`; učitaj i proveri sačuvane predikcije i podelu.
4. Pogledaj politike, ishode po grupama, development dijagnostiku, AURC i risk–coverage krive.
5. Sačuvaj analize unutar izvornog run foldera. Model se ne izvršava ponovo.

Rezultat schema 3.1 čuva `candidates`, `mapping_margin`, `applied_threshold`,
`decision`, `decision_reason`, `outcome` i `reference_rank_within_top_k`.
Uz to čuva poreklo fiksnog praga, model i način kodiranja, hash-eve ulaznih
fajlova, kanonskog URI/label kataloga i stvarne matrice vektora. Različite vrste
hash-eva identifikuju različite objekte i ne porede se međusobno.

U `threshold-policies/<export_id>/` nastaju JSON, Markdown, HTML, PNG i SVG. JSON čuva
parametre, hash izvornog rezultata i podele, development krivu, izabrane pragove,
ishode i risk–coverage podatke. Stari rezultati i pipeline prag se ne prepisuju.
Schema 3.0 i dalje može da se učita: top-1 podaci dovoljni su za analizu pragova, ali za
kandidate i marginu treba ponovo izvršiti mapiranje. Notebook 02 sada sadrži sve politike izbora praga i dijagnostiku. Notebook 03 čita ove izvoze i poredi izabranu politiku pod istim pretpostavkama kod svih konfiguracija. Ne podešava pragove ponovo.

Testovi iz foldera `notebooks`, bez modela i Neo4j:

```powershell
.\.venv\Scripts\python.exe -B -m unittest shared.tests.mapping.test_benchmark shared.tests.mapping.test_matching_and_trace -v
```

## Naučna osnova i ograničenje doprinosa

- [Franc, Prusa i Voracek (2023)](https://www.jmlr.org/papers/v24/21-0048.html) obrađuju odbijanje uz cenu greške i uz ograničenja. Ovde empirijski ocenjujemo heurističke skorove; ne tvrdimo da ispunjavaju njihove uslove optimalnosti.
- [Geifman i El-Yaniv (2017)](https://papers.nips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html) daju okvir selective risk/coverage. Njihov postupak statističke kontrole rizika ovde nije implementiran.
- [Traub i saradnici (2024)](https://arxiv.org/abs/2407.01032) objašnjavaju probleme uobičajenih metrika. Zato AURC koristimo dopunski; njihov AUGRC nije implementiran.

Odbijanje, margina, Recall@k i risk–coverage nisu nove naučne mere. Istraživački
doprinos treba dokazati integracijom, sledljivošću i eksperimentalnim ponašanjem
sistema za mapiranje u ontologiju sa mogućnošću uzdržavanja.

Notebook prikazuje glavne vrednosti, tabele politika, ishode po grupama i oba
AURC grafikona u jednom HTML izveštaju. Development i test ostaju jasno odvojeni;
razvojni AURC odeljak može da se proširi. Analiza se računa jednom.
