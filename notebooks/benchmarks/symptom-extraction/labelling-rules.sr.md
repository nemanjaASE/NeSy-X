# Pravila označavanja

[English](labelling-rules.md) | **Srpski**

[Nazad na benchmark](README.sr.md)

Pravila po kojima su napisani očekivani simptomi u oba skupa slučajeva.

1. **Očekivani simptom je naziv iz ontologije SYMP.** Tekst pacijenta je slobodan i ne mora da ga koristi.
2. **Označava se samo ono što piše u tekstu**, bez zaključivanja o bolesti ili uzroku.
3. **Koristi se najprecizniji naziv koji tekst podržava** (mesto bola, vrsta kašlja). Uz njega se ne navodi opštiji.
4. **Jedna tegoba je jedan simptom.** Isti umor se ne očekuje pod dva naziva.
5. **Ista tvrdnja dobija istu oznaku** u svakom slučaju.
6. **Simptom je poričen** i kada pacijent kaže da je nešto normalno, npr. *my temperature is normal*.
7. **Opcioni simptom** je tačan, ali se ne traži: SYMP nema naziv za njega ili tekst to ne kaže jasno. Njegovo
   izdvajanje ne povećava i ne smanjuje ocenu.

Gde su ova pravila ostavljala izbor, praćeno je uputstvo iz master rada (`prompts/thesis.md`).

## Pravila ocenjivanja

Za sve tekstove i modele koriste se ista tabela priznatih naziva (`datasets/accepted-terms.json`) i ista pravila.

1. **Nalaz je simptom zajedno sa polaritetom.** *Fever, prisutan* i *fever, poričen* su različiti nalazi.
2. **Priznat naziv ima isto značenje** kao očekivani, na primer *pyrexia* za *fever*.
3. **Reči za jačinu se zanemaruju** (*severe*, *splitting*), osim ako su deo očekivanog naziva.
4. **Tekst u zagradi i izmerena vrednost se zanemaruju**: *fever (39.2°C)* je *fever*.
5. **Dodat deo tela se zanemaruje kada očekivani naziv nema mesto**: *paresthesia of fingers* je *paresthesia*.
   Kada ga ima, mesto mora da se poklopi: *edema* nije *leg swelling*.
6. **Poseban simptom iz SYMP-a ne priznaje se umesto drugog**, osim ako znači isto.
7. **Odgovor koji ne može da se pročita** računa se kao odgovor bez simptoma.

Pravila od 4 do 6 i 116 naziva dodati su 25. decembra 2026, kada su rezultati na skupu za izbor modela bili poznati, a
pre nego što je ijedan model pokrenut na skupu za završnu proveru. Autor ih je odobrio sa spiska bez imena modela; AI
asistent koji ih je predložio video je greške izabranog modela.
