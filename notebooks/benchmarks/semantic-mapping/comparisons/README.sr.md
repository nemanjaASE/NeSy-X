# Poređenje modela

[English](README.md) | **Srpski**

[Nazad na semantičko mapiranje](../README.sr.md)

Notebook 01 čuva predikcije mapiranja, a 02 čuva analize izbora praga.
Notebook 03 poredi te sačuvane eksperimente bez učitavanja modela i bez novog
izbora praga. Posle promene zajedničkih Python modula restartuj kernel.

## Izbor eksperimenata

- `CONFIG_NAMES`: najmanje dve različite konfiguracije.
- `RUN_IDS`: opcioni ID-jevi foldera pokretanja, po nazivu konfiguracije.
- `ANALYSIS_IDS`: opcioni ID-jevi izvoza analize praga, po nazivu konfiguracije.
- `POLICY_NAME`: zajednička politika; podrazumevano `cost_sensitive_primary`.

Prazni rečnici ID-jeva biraju najnoviji podržani rezultat i najnoviji izvoz
analize, a zatim proveravaju kompatibilnost. Konkretni ID-jevi ponavljaju isti
izbor bez apsolutnih putanja. Ako zadati fajl ne postoji ili provera ne prođe,
ne bira se prećutno neki stariji izvoz.

Možeš porediti `cost_sensitive_primary`, `legacy`, sačuvane scenarije
`cost_sensitive_c_1` / `_4` / `_9`, ili `empirical_constraints`.
Fiksni prag iz svakog izvornog rezultata prikazuje se kao zasebna referenca.

## Uslovi poređenja

Svi modeli koriste isti test skup, katalog, protokol mapiranja i podelu.
Analize moraju odgovarati hash-u izvornog rezultata i development primerima.
Pretpostavke izbora moraju biti iste: cene greške, empirijska ograničenja,
težine grupa, kandidati za prag i pravila kod izjednačenja. Numerički pragovi
modela mogu biti različiti jer se raspodele njihovih skorova razlikuju.

Test metrike se ponovo računaju iz sačuvanih predikcija na već izabranom pragu.
Nedostajuća analiza, nedostajuća politika i neizvodljivi uslovi imaju različite
statuse. Nijedan od njih ne postaje nula ili zamenski legacy prag.

Glavne tabele i grafikoni koriste iste test primere. Preciznost, recall,
pokrivenost i rizik čitaj zajedno. CA/WA/AB brojači i NO_MATCH pogrešna
prihvatanja imaju poseban prikaz. EXACT kontrole i ceo istraživački skup
ostaju jasno odvojeni.

Recall@1/3/5 koristi zajedničke primere sa dovoljno kandidata na datom k.
AURC koristi samo primere koji imaju i sličnost i marginu kod svih modela.
Taj zajednički podskup može biti manji od punog test dela. Čuvaju se brojevi,
isključeni primeri i identitet korišćenih primera. Jednaki skorovi ulaze
zajedno; AURC sabira porast pokrivenosti pomnožen rizikom na kraju tog koraka.
To je površina, a ne procenat grešaka na jednom pragu. Zbirni prikaz uključuje NO_MATCH.

## Sačuvani fajlovi

Svaki izvoz dobija nov folder sa:

- `comparison.html`, `comparison.md`, `comparison.json` (šema 2.0).
- `comparison-metrics.csv`: precizne metrike i brojači, označeni delom skupa i stvarnim nazivom politike.
- `comparison-policy-status.csv`: statusi, pragovi, cena, kriterijum i poreklo rezultata/analiza.
- `comparison-retrieval.csv`: top-k rezultati i broj zajedničkih dostupnih primera.
- `comparison-aurc.csv`: AURC prema sličnosti i margini na istim primerima.
- `test-precision-recall-comparison`, `test-rejection-comparison` i `test-aurc-comparison`, svaki kao PNG od 300 dpi i SVG.

JSON beleži putanje i hash-eve izvora/analiza, pretpostavke, tačne pragove,
test ID-jeve i ID-jeve dijagnostičkih podskupova. Tabele prikazuju procente,
a CSV stope čuva kao brojeve od 0 do 1. AURC ostaje decimalna površina.

Istorijski izvozi se ne menjaju. Novi postupak ne čita stari `threshold-selection`;
koristi `threshold-policies` iz notebooka 02. Stari skorovi šeme 3.0 i dalje
omogućavaju poređenje pragova, dok se nedostajući kandidati i margine jasno
prikazuju kao nedostupni.

Poređenja su opisna, na ranije pregledanim sintetičkim i ontološkim primerima.
Ne podrazumevaju intervale pouzdanosti, testove značajnosti, kalibrisane
verovatnoće niti nezavisnu kliničku validaciju.
