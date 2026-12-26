# Modul za procenu nesigurnosti (UQM, korak 04)

[English](README.md) | **Srpski** · [Nazad na zajednički kod](../README.sr.md)

Odlučuje koliko se može verovati rezultatu jednog slučaja. Radi po utvrđenim pravilima, ne menja rangiranje i ne računa
verovatnoće.

```python
from shared import uqm

result = uqm.assess(mapping_trace, inference_result)
```

## Kako radi

![Četiri koraka UQM-a](../../../docs/assets/images/uqm-workflow.svg)

### 1. Check (provera)

| Provera | Nalazi problem kada | Ozbiljnost |
|---|---|---|
| C1 Recognition | Simptom nije prepoznat | Medium ili Low* |
| C2 Mapping confidence | Simptom je jedva prihvaćen ili je drugi pojam skoro jednako blizu | Medium ili Low* |
| C3 Polarity conflicts | Isti simptom je i prisutan i odsutan | High |
| C4 Lead | Prva bolest je tek malo ispred sledeće | Medium |
| C5 Evidence amount | Prva bolest se poklapa sa malo simptoma | Medium |
| C6 Exclusions | Nesiguran odsutan simptom isključio je bolest koja bi inače bila prva | High |
| C7 Explained symptoms | Prva bolest ne objašnjava sve simptome | Low |

\* Medium ako bi drugačije čitanje simptoma promenilo prvu bolest, a Low ako ne bi. UQM to proverava tako što ponovo
rangira bolesti sa drugim mogućim čitanjima. Ako nema jedne prve bolesti, ostaje Medium.

### 2. Grade (ozbiljnost)

**High:** predložena bolest možda nije prava. **Medium:** predlog je slabiji nego što izgleda. **Low:** vredi znati, ali
nije razlog za sumnju.

### 3. Decide (odluka)

Prvo pravilo koje važi određuje status:

1. Nijedna bolest nije predložena → **Insufficient evidence** (nedovoljno dokaza)
2. Više bolesti deli prvo mesto → **Cannot distinguish** (ne može da razlikuje)
3. Postoji razlog High ili Medium → **Uncertain** (nesigurno)
4. Inače → **Reliable** (pouzdano)

### 4. Ask (pitanja)

Predlaže simptome o kojima treba pitati: one koji razdvajaju slične bolesti, one koji bi podržali prvu bolest i nesigurne
odsutne simptome.

## Pragovi

Čuvaju se u `policy.json` (`uqm-rules-v4`). **Konačni su: rezultat testa važi samo za ove vrednosti.**

| Koristi ga | Vrednost | Kako je postavljen |
|---|---|---|
| C2, prisutni simptomi | 0,005 iznad praga; 0,005 od sledećeg pojma | Izabran na razvojnim podacima |
| C5 | Manje od 3 simptoma | Izabran na razvojnim podacima |
| C4 | 15% | Procenom, jer bi izbor isključio proveru |
| C2 i C6, odsutni simptomi | 0,02 i 0,03 | Procenom; stroži, jer pogrešno pročitan odsutan simptom može da isključi pravu bolest |

Izabrani su u [UQM benchmarku](../../benchmarks/uqm/README.sr.md) i zavise od modela za mapiranje.

## Fajlovi

| Fajl | Šta radi |
|---|---|
| `policy.py`, `policy.json` | Pragovi |
| `documents.py`, `context.py` | Proveravaju i pripremaju rezultate notebookova 02 i 03 |
| `checks.py`, `sensitivity.py` | Korak 1, uključujući druga moguća čitanja |
| `reasons.py` | Korak 2 |
| `assessment.py` | Korak 3 i glavna funkcija `assess` |
| `follow_up.py` | Korak 4 |
| `report.py` | Tabele notebooka 04 |
| `benchmark/` | Kod benchmarka |

## Ograničenja

- Greška se ne primećuje ako su sva moguća čitanja simptoma pogrešna.
- Razmatraju se samo bolesti koje sa pacijentom dele bar dva prepoznata simptoma.
- Greške jezičkog modela u notebooku 01 se ne procenjuju.
