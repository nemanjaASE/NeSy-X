# UQM benchmark

[English](README.md) | **Srpski** · [Nazad na benchmarkove](../README.sr.md)

**Pitanje:** kada UQM označi rezultat kao *Reliable*, da li je on zaista tačan?

## Rezultat

Test deo, slučajevi sa jednom vodećom bolešću (2.707 slučajeva, od toga 223 netačna):

| | |
|---|---:|
| Tačno bez UQM-a | 92,34% |
| Tačno kada je označeno kao Reliable | **99,96%** |
| Netačni odgovori označeni kao Reliable | 2 od 223 |
| Tačni odgovori označeni kao Reliable | 61,1% |

![Glavni rezultat UQM-a na test delu](../../../docs/assets/images/uqm-main-result.svg)

UQM ne propušta skoro nijednu grešku, ali je oprezan: sumnja u oko 4 od 10 tačnih odgovora. Od svih
3.984 test slučaja, Reliable dobija 35,6%.

Ovaj rezultat je konačan. Prvo su utvrđena pravila (`uqm-rules-v4`), pa je test deo pokrenut jednom.
Detalji: [`results.md`](results/e5-large-baseline/20261222T210617Z-7605ff74/results.md).

## Kako je testirano

1. **Slučajevi.** Sistem dobija simptome poznate bolesti i treba da je pronađe. Simptomi su napisani kao
   nazivi iz ontologije, kao sinonimi ili sa slovnim greškama; u nekim slučajevima je jedan simptom
   izostavljen ili je dodat simptom koji pacijent poriče.
2. **Dva dela.** 70% od 424 bolesti služi za izbor pragova, a 30% samo za konačan test.
3. **Izbor pragova.** Rezultati označeni kao Reliable moraju biti tačni bar 99% puta u svakoj formulaciji.
   Među takvim podešavanjima uzima se ono koje najviše tačnih odgovora označi kao Reliable.
4. **Postavljeno procenom.** Prag za malu prednost (15%) i pragovi za odsutne simptome postavljeni su
   ručno, pre upotrebe test dela.

U procentima svaka bolest ima istu težinu. Izjednačeni rezultati i slučajevi bez odgovora nisu u tabeli,
jer nikada ne mogu da dobiju Reliable.

## Notebookovi

Nijednom nisu potrebni baza ni model.

| Notebook | Šta radi |
|---|---|
| `00-build-cases` | Pravi slučajeve. Pokreće se jednom posle kloniranja. |
| `01-uqm-benchmark` | Pokreće UQM na jednom delu i čuva `results/`. **Test deo se ne pokreće ponovo.** |
| `02-limit-selection` | Poredi pragove na razvojnom delu i čuva `limit-selection/`. |

## Ograničenja

- Slučajevi potiču iz grafa znanja, a ne od stvarnih pacijenata.
- 440 od 864 bolesti ima samo jedan simptom i ne može da se testira.
- Slovne greške su veštačke, a samo 134 od 305 simptoma ima sinonim ili parafrazu.
- Protivrečni simptomi (C3) i nesigurna isključenja (C6) ne pojavljuju se u test delu. Nesigurna
  isključenja se posebno proveravaju u notebooku 02, na slučajevima izabranim zato što mapiranje greši.
- Izrazi za mapiranje su već bili viđeni kada su birani pragovi mapiranja.
