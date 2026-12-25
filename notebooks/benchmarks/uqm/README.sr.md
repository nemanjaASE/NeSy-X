# UQM benchmark

[English](README.md) | **Srpski**

[Nazad na benchmarkove](../README.sr.md)

Ovaj benchmark ocenjuje modul za procenu nesigurnosti (UQM): da li njegov status
razdvaja rezultate kojima se može verovati od onih kojima ne može. Pipeline
notebook za jedan slučaj,
[`04-uncertainty-quantification.ipynb`](../../pipeline/execution/04-uncertainty-quantification.ipynb),
koristi isti modul, `shared/uqm/`.

## Redosled pokretanja

1. `00-build-cases.ipynb` (bez baze i bez modela). Pravi test slučajeve sa
   poznatim odgovorom iz zamrznutog snimka bolesti i skupa za semantičko
   mapiranje, i proverava da izabrano pokretanje mapiranja pokriva svaki izraz.
   `OVERWRITE = False` štiti postojeće slučajeve. Fajl sa slučajevima se ne čuva
   u git-u; posle kloniranja jednom pokreni ovaj notebook da ga obnoviš. Mora da
   se poklopi sa otiskom iz manifesta.
2. `01-uqm-benchmark.ipynb` (bez baze i bez modela). Mapira svaki izraz pomoću
   sačuvanog pokretanja mapiranja i pragova po polaritetu iz konfiguracije,
   rangira bolesti na snimku, pokreće UQM i poredi odgovor sa ciljnom bolešću.
   Jedno pokretanje ocenjuje jedan deo: `development` dok se biraju pragovi UQM-a,
   `test` samo jednom, za konačan rezultat.
3. `02-limit-selection.ipynb` (bez baze i bez modela). Na razvojnom delu
   isprobava druge vrednosti pragova UQM-a, bira jedno podešavanje po utvrđenom
   kriterijumu i proverava ga na pogrešno pročitanim odsutnim simptomima. Ne menja pravila UQM-a.

## Struktura

- `datasets/uqm-cases.json`: ciljne bolesti (deo, broj simptoma, najbliži konkurent) i svi slučajevi; ne čuva se u git-u.
- `datasets/dataset-manifest.json`: parametri, otisci izvora, statistika i otisak fajla sa slučajevima.
- `configs/<naziv>.json`: konfiguracija i sačuvano pokretanje mapiranja, pragovi mapiranja po polaritetu i `min_match`.
- `results/<konfiguracija>/<run_id>/results.md`: ocenjeni deo, verzija pravila, pragovi i svi sažeci.
- `results/<konfiguracija>/<run_id>/uqm-benchmark-results.json`: isti sažeci, otisci (slučajevi, pokretanje mapiranja, pravila UQM-a, implementacija) i kratak zapis za svaki slučaj; ne čuva se u git-u.
- `limit-selection/<konfiguracija>/<run_id>/`: `results.md` i `limit-selection.json` iz notebooka 02.

## Odgovori i pokazatelji

Rangiranje svakog slučaja poredi se sa ciljnom bolešću: **tačno** (samo ciljna
bolest je prva), **izjednačeno** (ciljna bolest deli najviši skor), **pogrešno**
(prva je druga bolest) ili **bez odgovora** (nijedna bolest nije predložena).
Svaka bolest ima istu težinu unutar scenarija (težine slučajeva).

Izjednačeni i izostali odgovori čitaju se direktno iz rezultata zaključivanja i
nikada ne dobijaju status Reliable. Kada bi se računali kao otkrivene greške,
provere bi izgledale bolje nego što jesu. Zato glavni pokazatelji obuhvataju
samo slučajeve sa **jednom vodećom bolešću**:

| Pokazatelj | Značenje |
|---|---|
| Correct when Reliable | Udeo rezultata sa statusom Reliable čiji je odgovor tačan; poredi se sa udelom tačnih odgovora bez UQM-a. |
| Incorrect answers marked Reliable | Broj pogrešnih odgovora koje UQM nije otkrio. |
| Correct answers marked Reliable | Udeo tačnih odgovora prihvaćenih kao Reliable; niska vrednost znači da je UQM previše oprezan. |

Notebook prikazuje i odgovore iza svakog statusa, iste pokazatelje po
scenariju i ishod mapiranja po formulaciji. Da bi se video doprinos svake
provere, status se ponovo određuje bez ijedne provere, samo sa dve provere
rangiranja (C4 i C5) i bez svake provere pojedinačno.

## Izbor pragova

Od svih kombinacija isprobanih vrednosti, podešavanje zadovoljava uslov ako su
njegovi rezultati sa statusom Reliable tačni bar 99% puta **u svakoj
formulaciji**; među njima se bira ono koje najviše tačnih odgovora označi kao
Reliable. Unakrsna provera sa pet grupa bolesti pokazuje da li izbor važi i za
bolesti na kojima nije pravljen.

Dve odluke nisu prepuštene kriterijumu. Obe su donete posle prve pretrage na
razvojnom delu, a pre upotrebe test dela:

- C4 je fiksiran na 15%; sam kriterijum bi ga postavio na 0% i time isključio.
- Pragovi za odsutne simptome zadržavaju strože vrednosti, postavljene procenom.

Pragovi pravila `uqm-rules-v4` potiču iz pokretanja `20261222T205510Z-c0acb3e6`.

U običnim slučajevima odsutni simptom nikada ne isključuje ciljnu bolest. Taj
rizik posebno ispituju **stres-slučajevi**: pacijent istinito poriče simptom,
mapiranje ga pročita kao simptom ciljne bolesti i ona bude isključena. Izabrani
su baš zato što mapiranje greši, pa pokazuju da li UQM primećuje takve greške, a
ne koliko su one česte. Nastaju pri pokretanju notebooka 02 i nisu deo datoteke
`uqm-cases.json`.

## Konačan rezultat

Pravila `uqm-rules-v4` su commitovana pre nego što je test deo ocenjen, jednom
(pokretanje `20261222T210617Z-7605ff74`). Slučajevi sa jednom vodećom bolešću:

| | Razvojni deo | Test deo |
|---|---:|---:|
| Slučajevi (netačni) | 5.225 (559) | 2.707 (223) |
| Tačno bez UQM-a | 90,79% | 92,34% |
| Tačno kad je Reliable | 99,96% | 99,96% |
| Najniže od tri formulacije | 99,82% | 99,81% |
| Netačni odgovori označeni kao Reliable (slučajevi) | 2 | 2 |
| Tačni odgovori označeni kao Reliable | 59,4% | 61,1% |

![Glavni rezultat UQM-a na test delu](../../../docs/assets/images/uqm-main-result.svg)

Slika obuhvata 2.707 od 3.984 test slučaja, one sa jednom vodećom bolešću. Osa u delu a počinje od 80%.
U procentima se svaka bolest računa podjednako unutar scenarija, pa se 2 od 223 netačna slučaja vide kao 0,3%.

Od svih test slučajeva, uključujući izjednačene i one bez odgovora, 35,6% dobija
Reliable. Provere C3 i C6 nisu reagovale ni na jednom test slučaju; videti
Ograničenja.

## Slučajevi

Svaka bolest sa bar `min_match` simptoma je cilj (424 od 864 za `min_match = 2`;
440 bolesti ima samo jedan simptom i nikada ne može biti predložena). Njeni
simptomi se zadaju izrazima iz skupa za semantičko mapiranje, pa svaki slučaj
kasnije prolazi kroz prave odluke mapiranja.

| Izbor | Opcije |
|---|---|
| Formulacija | `exact`: naziv iz ontologije. `natural`: sinonim ili parafraza gde postoji, inače naziv. `typo`: veštačka slovna greška. |
| Zadati simptomi | `full`: svi simptomi. `drop_1`: izostavlja se jedan po jedan simptom, težina 1 / broj simptoma. |
| Odsutan simptom | `none`, ili `competitor`: najinformativniji simptom najbliže konkurentske bolesti koji ciljna bolest nema (istinito „nemam“). |

Najbliži konkurent je druga bolest sa najvišim skorom, uz pun spisak simptoma
ciljne bolesti, koja ima simptom koji ciljna bolest nema. Kada simptom ima više
izraza izabrane vrste, jedan se bira generatorom sa seed-om iz identifikatora
slučaja i simptoma.

Ciljne bolesti se dele na razvojni (70%) i test deo (30%) sa fiksnim seed-om;
bolesti sa identičnim spiskom simptoma ostaju u istom delu. Pragovi UQM-a se
biraju na razvojnim slučajevima, a rezultati se prijavljuju na test slučajevima.

## Konfiguracija `e5-large-baseline`

Odluke mapiranja dolaze iz sačuvanog `e5-large-baseline` pokretanja benchmarka
semantičkog mapiranja: isti model, revizija i kodiranje (bez prefiksa) kao u
pipeline notebooku 02, sa njegovim pragovima po polaritetu (prisutni 0.90,
odsutni 0.95). Na sedam izraza iz primera u pipeline-u, ovo pokretanje daje iste
sličnosti prva dva kandidata kao pipeline trace, do šeste decimale, pa benchmark
ocenjuje isto mapiranje koje koristi pipeline.

## Ograničenja

- Slučajevi su izvedeni iz samog grafa znanja; nisu zapisi o pacijentima.
  Proveravaju da li UQM prepoznaje kada sistemu nedostaju pouzdane informacije,
  a ne kliničku tačnost.
- Prirodne formulacije pokrivaju 134 od 305 pojmova simptoma povezanih sa
  bolestima; ostali simptomi koriste naziv. Slovne greške su veštačke.
- Odsutni simptomi su istiniti i nijedan slučaj ne protivreči sam sebi, pa se
  sukobi polariteta (C3) i nesigurna isključenja (C6) u notebooku 01 jedva
  testiraju. Notebook 02 ih proverava na stres-slučajevima, od kojih većina koristi
  niži prag za odsutne simptome (0.90) nego pipeline (0.95).
- Izrazi za mapiranje su već bili pregledani kada su birani pragovi mapiranja;
  sopstvena podela skupa za mapiranje je retrospektivna.
