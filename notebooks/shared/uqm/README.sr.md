# Modul za procenu nesigurnosti (UQM)

[English](README.md) | **Srpski**

UQM procenjuje koliko se može verovati rezultatu jednog slučaja. Nalazi se
između zaključivanja o bolestima (`03-inference-and-scoring.ipynb`) i XAI
objašnjenja. Nikada ne menja rangiranje i ne pretvara skorove u verovatnoće.
Radi u četiri koraka (**Check**, **Grade**, **Decide**, **Ask**), i svaki korak
daje jedno polje rezultata.

```python
from shared import uqm

result = uqm.assess(mapping_trace, inference_result)
```

Paket `shared/uqm/` ne čita fajlove, ne učitava modele i ne pristupa bazi. Pipeline
i benchmarkovi koriste istu funkciju. Pipeline notebook
[`04-uncertainty-quantification.ipynb`](../../pipeline/execution/04-uncertainty-quantification.ipynb)
čita oba fajla, poziva `assess` i čuva rezultat, sa otiscima ulaznih fajlova i
vremenom, u `results/uncertainty-quantification/uqm_result.json`.

## Moduli

| Modul | Odgovornost |
|---|---|
| `policy.py` + `policy.json` | Verzija pravila i pragovi; provera fajla sa pravilima. |
| `documents.py` | Šeme ulaza i izlaza; provera da oba ulaza opisuju isti slučaj. |
| `context.py` | Vrednosti izvedene jednom po slučaju (vodeća bolest, prihvaćena mapiranja, nesigurna čitanja). |
| `sensitivity.py` | Da li bi drugo čitanje nalaza promenilo vodeću bolest. |
| `checks.py` | Korak 1: sedam provera C1–C7; svaka vraća razloge ili `None` kada ne može da se izvrši. |
| `reasons.py` | Korak 2: razlozi i njihova ozbiljnost. |
| `assessment.py` | Korak 3: odluka o statusu; `assess`, ulazna funkcija. |
| `follow_up.py` | Korak 4: predložena pitanja. |
| `report.py` | HTML izveštaji za pipeline notebook 04. |
| `benchmark/` | [UQM benchmark](../../benchmarks/uqm/README.sr.md). |

## Ulaz

| Izvor | Dokument | Šta UQM čita |
|---|---|---|
| Semantičko mapiranje (02) | `mapping_trace.json` (`semantic-mapping-trace-v2`) | Za svaki nalaz: polaritet, prihvaćeno ili uzdržano, sličnost, primenjeni prag, razlika do sledećeg kandidata; konflikti polariteta. |
| Zaključivanje (03) | `inference_result.json` (`disease-inference-result-v1`) | Uključene bolesti sa skorovima, intervalima ranga i poklopljenim/nedostajućim simptomima; isključene bolesti sa blokirajućim simptomima. |
| Graf znanja (preko 03) | `inference_result.json` → `knowledge.symptom_disease_counts` (`{uri: n}`) i `knowledge.symptom_weights` (`{naziv: IC težina}`) | Sa koliko bolesti je povezan svaki prepoznati simptom, i IC težina svakog kandidata u trace-u mapiranja. Notebook 03 čita oba u istoj konekciji kao i rangiranje. Bez brojeva se neobjašnjeni simptomi koji nisu povezani ni sa jednom bolešću ne navode posebno; bez težina se razlozi mapiranja ne mogu proveriti na rangiranju i ostaju srednji. `assess(..., knowledge=...)` može da zameni oba. |

Oba dokumenta moraju opisivati isti slučaj: isti `case_id` i iste prihvaćene
prisutne i odsutne simptome. U suprotnom `assess` izaziva `ValueError`.

## Četiri koraka

![Četiri koraka UQM-a](../../../docs/assets/images/uqm-workflow.svg)

| Korak | Šta radi | Izlaz |
|---|---|---|
| 1 · Check | Izvršava sedam provera C1–C7 nad slučajem. | `checks`: `passed`, `flagged` ili `not_checked` |
| 2 · Grade | Svaku aktiviranu proveru pretvara u razlog sa ozbiljnošću. | `reasons`, najozbiljniji prvi |
| 3 · Decide | Primenjuje pravila za status redom. | `status` |
| 4 · Ask | Predlaže simptome čiji odgovori mogu da potvrde ili promene rezultat. | `follow_up` |

### Korak 1 · Check

| ID | Provera | Razlog kada je aktivirana | Ozbiljnost |
|---|---|---|---|
| C1 | `recognition` | `unrecognised_symptom`: nalaz nije mapiran i nije korišćen. `unrecognised_together`: više neprepoznatih nalaza koji mogu da promene vodeću bolest samo zajedno. | srednja ako drugo čitanje može da promeni vodeću bolest, inače niska; `unrecognised_together` je srednja |
| C2 | `mapping_confidence` | `uncertain_mapping`: sličnost jedva iznad praga ili je sledeći kandidat skoro jednako blizu. | srednja ako drugo čitanje može da promeni vodeću bolest, inače niska |
| C3 | `polarity_conflicts` | `polarity_conflict`: simptom prijavljen i kao prisutan i kao odsutan. | visoka |
| C4 | `lead` | `small_lead`: vodeća bolest je tek malo ispred sledeće. | srednja |
| C5 | `evidence_amount` | `little_evidence`: vodeća bolest se poklapa sa malo simptoma. | srednja |
| C6 | `exclusions` | `exclusion_changes_leader`: bolest koju je isključio odsutni simptom nesiguran po C2 bila bi iznad vodeće. Isključenje zbog sigurno pročitanog odsutnog simptoma je opravdano i nije razlog. | visoka |
| C7 | `explained_symptoms` | `unexplained_symptoms`: prijavljeni simptomi koje vodeća bolest nema; oni koji u grafu nisu povezani ni sa jednom bolešću navode se posebno (`linked_to_no_disease`). | niska |

C5 i C7 su `not_checked` kada nijedna bolest nije predložena, a C4 i kada više
bolesti deli najveći skor.

### Korak 2 · Grade

| Ozbiljnost | Značenje | Uticaj na status |
|---|---|---|
| High (visoka) | Predložena bolest možda nije prava. | Sprečava Reliable. |
| Medium (srednja) | Predlog važi, ali je slabiji nego što izgleda. | Sprečava Reliable. |
| Low (niska) | Vredi znati; nije razlog za sumnju u predlog. | Nema. |

Svaki razlog ima `id`, `severity`, čitljivu poruku `message` i dokaz `evidence`
preuzet iz ulaznih dokumenata.

**Da li bi drugo čitanje promenilo vodeću bolest?** Neprepoznat ili nesigurno
pročitan nalaz (C1, C2) je bitan samo ako njegovo čitanje može da promeni
odgovor. Za takav nalaz UQM ponovo boduje bolesti iz rezultata zaključivanja za
svako drugo čitanje: bez pojma (za prihvaćen nalaz) ili kao svaki drugi
kandidat sačuvan u trace-u, kao prisutan ili odsutan prema polaritetu nalaza.
Razlog je srednji ako neko čitanje dovede drugu bolest na prvo mesto (ili
nijednu), a inače nizak; dokaz beleži `could_change_leader`, čitanje i novu
vodeću bolest. Kada je više nalaza neprepoznato i nijedan sam ne menja vodeću
bolest, čitaju se i zajedno kao najbliži pojmovi (`unrecognised_together`).

Ponovno bodovanje koristi IC težine iz `knowledge.symptom_weights` i obuhvata
samo bolesti navedene u rezultatu zaključivanja; bolest sa manje od `min_match`
poklopljenih simptoma nije navedena i ne može se uzeti u obzir. Provera traži
jednu vodeću bolest; inače razlog ostaje srednji. Pogrešno čitanje čiji su svi
kandidati pogrešni pojmovi ovako se ne može otkriti.

### Korak 3 · Decide

Prvo pravilo koje važi određuje status. Pravila 1 i 2 čitaju se direktno iz
rezultata zaključivanja; to nisu provere.

1. Nijedna bolest nije predložena → **Insufficient evidence** (nedovoljno dokaza)
2. Više bolesti deli najveći skor → **Cannot distinguish** (ne može da razlikuje)
3. Postoji razlog visoke ili srednje ozbiljnosti → **Uncertain** (nesigurno)
4. Inače → **Reliable** (pouzdano)

### Korak 4 · Ask

| Tip | Kada |
|---|---|
| `confirm_absent` | C6 je aktivirana: nesigurno pročitan odsutan simptom isključio je bolest koja bi inače bila prva. |
| `support_leader` | Status Uncertain: neprijavljeni simptomi vodeće bolesti. |
| `distinguish` | Simptomi koje ima samo jedna od izjednačenih (ili bliskih, C4) bolesti. |
| `knowledge_limit` | Izjednačene bolesti imaju identične spiskove simptoma; ništa ih ne može razlikovati. |

## Pravila i pragovi

Pragovi i verzija pravila čuvaju se u `shared/uqm/policy.json` (`uqm-rules-v4`);
provere, ozbiljnost i redosled pravila za status su fiksni u `checks.py`, `reasons.py` i `assessment.py`.

| Podešavanje | Koristi ga |
|---|---|
| `borderline_acceptance`, `ambiguous_mapping_margin` | C2, za prisutne simptome. |
| `absent_borderline_acceptance`, `absent_ambiguous_mapping_margin` | C2, za odsutne simptome; i C6 (isključenje je razlog samo kad je odsutni simptom nesiguran po ovim granicama). |
| `small_relative_lead` | C4. |
| `few_matched_symptoms` | C5. |
| `max_follow_up_symptoms` | Korak 4: broj simptoma po pitanju i broj bolesti koje se porede. Ne utiče na status. |

Odsutni simptomi imaju posebne pragove, jer pogrešno pročitan odsutni simptom
izbacuje bolest sa liste, a pogrešno pročitan prisutni samo menja rezultat.

Sadašnje vrednosti su postavljene na sledeći način; test deo benchmarka nije
korišćen:

| Pragovi | Vrednost | Kako su postavljeni? |
|---|---|---|
| C2, prisutni simptomi | 0,005 i 0,005 | Izabrani na razvojnom delu [UQM benchmarka](../../benchmarks/uqm/README.sr.md). |
| C5 | 3 | Izabran na isti način. |
| C4 | 0,15 | Procenom: sam kriterijum izbora bi isključio proveru. |
| C2 i C6, odsutni simptomi | 0,02 i 0,03 | Procenom; provereni na pogrešno pročitanim odsutnim simptomima. |

Pragovi za sličnost i razliku zavise od modela za mapiranje i njegovih
podešavanja. Verzija se ne menja automatski; promeni je ručno kad god se
promeni neka vrednost.

## Izlaz (`uqm-result-v1`)

`case_id`, `inputs` (otisak trace-a, otisak upita, da li je znanje o grafu bilo
dostupno), `policy` (verzija, status, pragovi), `status`, `status_label`,
`status_description`, `leading` (bolest ili bolesti na prvom mestu),
`alternatives` (do tri sledeće bolesti), `reasons` (poređani po ozbiljnosti),
`checks` (`passed`, `flagged` ili `not_checked`) i `follow_up`. Notebook 04
dodaje `created_at` i `sources` (putanje ulaza i SHA-256 rezultata
zaključivanja).

## Van obima

UQM ne ispravlja mapiranja, ne rangira bolesti ponovo i ne procenjuje
pouzdanost LLM ekstrakcije simptoma (notebook 01).
