# Izmene primera i rečnika

Izmene su odobrene i unete 24. 12. 2026. Kolona *Sada* prikazuje staro stanje, a *Predlog* novo.

## 1. Sporni primeri

U tabelama su označeni sa ❓.

| Pitanje | Primeri | Odluka |
|---|---|---|
| **1.** Da li su „small red spots“ petehije ili samo osip? | S012, S035, S053 | Osip, jer su petehije već zaključak lekara. |
| **2.** Da li „running to the bathroom every 10 minutes“ znači proliv? | S023 | Priznaje se, ali se ne traži, jer nije jasno rečeno. |
| **3.** Da li „everything hurts“ znači i bol u mišićima i zglobovima? | S038, S058 | Traži se samo „body ache“, a ostala dva se ne kažnjavaju. |
| **4.** Šta sa otečenim zglobovima, kojih nema u ontologiji? | S094 | Priznaju se, ali se ne traže. |
| **5.** Da li se uz iskašljavanje krvi traži i kašalj, kada ga pacijent posebno navede? | E073 | Priznaje se, ali se ne traži. |

## 2. Pravila

1. **Tačan odgovor je naziv simptoma iz ontologije SYMP.** Tekst pacijenta je slobodan i ne mora da koristi te nazive.
2. **Označava se samo ono što piše u tekstu**, bez zaključivanja o bolesti ili uzroku.
3. **Koristi se najprecizniji naziv koji tekst podržava** (mesto bola, vrsta kašlja). Uz njega se ne navodi i opštiji.
4. **Jedna tegoba je jedan simptom.** Isti umor se ne traži pod dva naziva.
5. **Ista rečenica dobija istu oznaku** u svim primerima.
6. **Poricanje** je i kada pacijent kaže da je nešto normalno, npr. „my temperature is normal“.
7. **„Može, ali ne mora“** je nova, treća vrsta oznake. Koristi se za tačan simptom kojeg nema u ontologiji i za ono što nije jasno rečeno. Model zbog toga ne dobija i ne gubi poene.

~~Precrtano~~ se briše, a **podebljano** je novo. Poricani simptomi se ne menjaju, pa nisu prikazani.

## 3. Skup za izbor modela (39 od 100)

| Primer | Tekst pacijenta | Sada | Predlog | Može, ali ne mora | Zašto |
|---|---|---|---|---|---|
| S012 ❓ | My whole body itches, I have a rash and small red spots. | itching, rash, ~~petechiae~~ | rash, itching | — | „Small red spots“ ne znači nužno petehije (tačkasta krvarenja), to je već zaključak. Osip je već naveden. |
| S013 | I have a cough with blood in the sputum and chest pain when I breathe deeply. | ~~cough~~, hemoptysis, pleuritic chest pain | hemoptysis, pleuritic chest pain | — | Uputstvo: uz precizniji simptom ne navodi se opštiji (cough). |
| S014 | My lymph nodes on my neck are swollen and painful to the touch. | lymphadenopathy, ~~neck pain~~ | lymphadenopathy | painful lymph glands | Bole čvorovi, a ne vrat. |
| S016 | Pain under my right ribs, nausea, and I'm vomiting bile. | ~~abdominal pain~~, nausea, vomiting | **right upper quadrant abdominal pain**, nausea, vomiting | — | Mesto bola je navedeno, kao u S037. |
| S017 | I feel weakness in my legs, it's hard to walk and climb stairs. | leg weakness | leg weakness, **abnormality of gait** | — | „Hard to walk“ je otežan hod, kao u S075. |
| S018 | I have a wound on my skin that won't heal and is oozing. | ~~skin lesion~~, ~~skin ulcer~~ | **poor wound healing**, **wound discharge** | skin lesion | Ontologija ima tačne nazive za ranu koja ne zarasta i ranu koja curi. |
| S022 | I'm coughing like crazy, my throat is dry and it burns when I swallow. | cough, pharynx inflammation | cough, pharynx inflammation | dry throat, odynophagia | „Dry throat“ i „odynophagia“ su tačni, ali ih nema u ontologiji. |
| S023 ❓ | My stomach hurts terribly, I have cramps and I'm running to the bathroom every 10 minutes. | abdominal pain, abdominal cramp, ~~diarrhea~~ | abdominal pain, abdominal cramp | diarrhea | Odlazak u toalet na 10 minuta može da bude i proliv i često mokrenje. |
| S024 | I feel like a rag, I have no energy, I can barely get out of bed. | fatigue, ~~weakness~~, ~~malaise~~ | fatigue | weakness, malaise | Pacijent opisuje jednu tegobu, a tražili smo tri naziva. |
| S026 | Headache, nausea, dizziness, I feel awful, like I'm going to collapse. | headache, malaise, nausea, dizziness | headache, malaise, nausea, dizziness | lightheadedness | „Going to collapse“ može, ali ne mora da se izdvoji. |
| S028 | I have chills, I'm shaking, and my teeth are chattering even though it's warm. | chills, ~~shakes~~, ~~teeth chattering~~ | chills | shakes, teeth chattering | Jedna tegoba. „Teeth chattering“ nije u ontologiji. |
| S030 | I'm vomiting, I feel nauseous, and my stomach is turning. | vomiting, nausea, ~~abdominal discomfort~~ | vomiting, nausea | abdominal discomfort | „My stomach is turning“ je najčešće drugi način da se kaže mučnina. |
| S031 | I have a fever and a cough with phlegm, sometimes with blood in it. | fever, ~~cough~~, hemoptysis | fever, **wet cough**, hemoptysis | — | Kašalj sa šlajmom je u ontologiji „wet cough“. |
| S033 | I have diarrhea with mucus and blood, and my stomach is burning. | ~~diarrhea~~, ~~bloody stool~~, abdominal pain, ~~mucus in stool~~ | **bloody diarrhea**, abdominal pain | mucus in stool | Precizniji naziv umesto dva opštija. Sluz u stolici nije u ontologiji. |
| S035 ❓ | I have small red spots on my skin, they don't itch but look bad. | ~~petechiae~~ | **rash** | — | Isto kao S012: tačkice nisu nužno petehije. |
| S038 ❓ | I have a fever of 39°C, a splitting headache, and everything hurts. | fever, headache, body ache | fever, headache, body ache | muscle pain, joint pain | Uputstvo za „whole body hurts“ traži sva tri, a pacijent ih ne navodi pojedinačno. |
| S040 | I've been coughing for a week, dry, worst at night, and I'm short of breath. | dry cough, dyspnea | dry cough, dyspnea | nocturnal cough | Tačno, ali nije u ontologiji. |
| S043 | My throat hurts terribly, swallowing is hard, and my fever has spiked. | pharynx inflammation, dysphagia, ~~high fever~~ | pharynx inflammation, dysphagia, **fever** | — | „Spiked“ znači da je skočila, a ne da je visoka. „High fever“ se i dalje priznaje. |
| S044 | Everything hurts — muscles, back, joints — like I ran 10 km. | muscle pain, backache, joint pain | muscle pain, backache, joint pain | body ache | Uputstvo u sličnom primeru navodi i „body ache“. |
| S048 | Dry cough, worst at night, and I feel like I'm running out of air. | dry cough, dyspnea | dry cough, dyspnea | nocturnal cough | Kao S040. |
| S049 | Pain in the lower right abdomen, I feel nauseous and have a fever. | ~~abdominal pain~~, nausea, fever | **right lower quadrant abdominal pain**, nausea, fever | — | Mesto bola je navedeno, kao u E079. |
| S050 | My eyes are red, they burn, they're watering, and I can't stand light. | bloodshot eye, photophobia, excessive tearing, ~~eye burning~~ | bloodshot eye, photophobia, excessive tearing | eye burning | „Eye burning“ nije u ontologiji, a ne navodi ga ni primer u uputstvu. |
| S051 | I have bloody diarrhea, intestinal cramps, and weakness. | bloody diarrhea, ~~intestinal cramp~~, weakness | bloody diarrhea, **abdominal cramp**, weakness | — | „Intestinal cramp“ nije u ontologiji. |
| S053 ❓ | My whole body itches, I have small red spots, and I feel run down. | itching, ~~petechiae~~, ~~fatigue~~ | itching, **rash**, **malaise** | — | Tačkice kao u S012. „Run down“ je malaise, kao u S005. |
| S055 | I have a cough with phlegm, sometimes with blood, and my chest hurts when I cough. | ~~cough~~, chest pain, hemoptysis | **wet cough**, chest pain, hemoptysis | — | Kao S031. |
| S056 | I feel like I've been run over by a truck, totally exhausted and without any strength. | fatigue, weakness, ~~exhaustion~~ | fatigue, weakness | malaise, body ache | Isti umor je tražen dva puta. |
| S057 | Pain under my right ribs, nausea, and I look slightly yellow in the face. | ~~abdominal pain~~, nausea, jaundice | **right upper quadrant abdominal pain**, nausea, jaundice | — | Kao S016. |
| S058 ❓ | I have a fever, I'm shaking, everything aches, and my head feels like it's going to explode. | fever, ~~shaking~~, body ache, headache | fever, **chills**, body ache, headache | muscle pain, joint pain | „Shaking“ nije u ontologiji. Uz temperaturu je to „chills“, kao u E091. Bolovi kao u S038. |
| S064 | I've been completely exhausted for 4 days — weak, run down, no appetite — but no fever or specific pain. | exhaustion, weakness, loss of appetite | exhaustion, weakness, loss of appetite, **malaise** | — | „Run down“ je malaise, kao u S005. |
| S067 | For a week everything has hurt — muscles, joints, back, head, I'm tired — but no cough, no fever, no rash. | muscle pain, joint pain, backache, headache, fatigue | muscle pain, joint pain, backache, headache, fatigue | body ache | Kao S044. |
| S068 | I have trouble breathing when I lie down, chest tightness, heart racing, I'm anxious, something feels wrong — but no fever or cough. | orthopnea, chest tightness, palpitation, anxiety | orthopnea, chest tightness, palpitation, anxiety | dyspnea, malaise | Uputstvo u istom takvom primeru navodi i „dyspnea“. „Something feels wrong“ nije jasan simptom. |
| S070 | My stomach hurts, I'm bloated, I have cramps and nausea, but no fever, no bloody diarrhea, no vomiting blood. | abdominal pain, ~~cramp~~, nausea, bloating | abdominal pain, **abdominal cramp**, nausea, bloating | — | Uputstvo: grčevi uz bol u stomaku su „abdominal cramp“. |
| S071 | I feel awful — tired, weak, heavy-headed, irritable, sleeping badly — but no fever or localized pain. | weakness, tiredness, irritability, ~~headache~~, ~~insomnia~~, malaise | weakness, tiredness, irritability, malaise, **sleep disturbance** | headache | Teška glava nije isto što i glavobolja. „Sleeping badly“ kao u S078. |
| S072 | I have red eyes, they burn, they're watering, light sensitivity — but no fever, no headache, no runny nose. | bloodshot eye, excessive tearing, photophobia, ~~eye burning~~ | bloodshot eye, excessive tearing, photophobia | eye burning | Kao S050. Time poništavam svoju raniju dopunu. |
| S073 | I've been coughing for 10 days, dry, worst at night, sometimes my chest hurts when I cough — but no bloody sputum or fever. | dry cough, chest pain | dry cough, chest pain | nocturnal cough | Kao S040. |
| S078 | I feel exhausted, no energy, sleeping badly, irritable, my pulse races when I lie down — but no pain or fever. | fatigue, ~~exhaustion~~, ~~lack of energy~~, irritability, sleep disturbance, palpitation | fatigue, irritability, sleep disturbance, palpitation | — | Isti umor je tražen tri puta. „Lack of energy“ nije u ontologiji. |
| S094 ❓ | My joints are swollen and I have a blue tint to my lips. | ~~swelling symptom~~, cyanosis | cyanosis | joint swelling | „Swelling symptom“ je naziv kategorije, a otok zgloba nema svoj naziv u ontologiji. |
| S095 | I'm having trouble speaking, my words are slurred. | slurred speech, ~~dysarthria~~ | slurred speech | — | Jedna tegoba, tražena dva puta. „Dysarthria“ se priznaje. |
| S097 | I have a sharp pain in my chest when I cough and I'm coughing up phlegm. | chest pain, ~~phlegm~~, ~~cough~~ | chest pain, **wet cough** | — | Kašalj sa šlajmom je „wet cough“. |

## 4. Skup za završnu proveru (4 od 100)

| Primer | Tekst pacijenta | Sada | Predlog | Može, ali ne mora | Zašto |
|---|---|---|---|---|---|
| E073 ❓ | The cough has lasted for two months now. Lately I've been coughing up blood. I sweat through my pyjamas at night and I've lost weight. I've never smoked. | ~~cough~~, hemoptysis, night sweats, weight loss | hemoptysis, night sweats, weight loss | cough | Kašalj je naveden i posebno, pa se ne kažnjava ako ga model izdvoji. |
| E080 | I've been feeling down since I lost my job. I sleep badly, I'm irritable with the children and I can't concentrate on anything. I'm exhausted by noon. | depression, ~~insomnia~~, irritability, concentration difficulty, exhaustion | depression, **sleep disturbance**, irritability, concentration difficulty, exhaustion | — | „Sleep badly“ kao u S078. |
| E082 | cant stop cougihng, chest hurts wen i breath in | cough, ~~chest pain~~ | cough, **pleuritic chest pain** | — | Bol pri udisaju, kao u S013. |
| E092 | lower bak pain 3 weeks, no numbnes in legs | ~~backache~~ | **low backache** | — | Ontologija ima poseban naziv za bol u donjem delu leđa. |

## 5. Rečnik priznatih izraza

### Više se ne priznaje

| Tačan odgovor | Izrazi koji se brišu | Zašto |
|---|---|---|
| abdominal cramp | cramp | Nije navedeno mesto |
| abdominal pain | epigastric abdominal pain, epigastric pain, right lower quadrant abdominal pain, right upper quadrant abdominal pain, abdominal pain lower right quadrant, lower right abdominal pain, right lower quadrant pain, right rib pain, right subcostal pain, right upper abdominal pain, right upper quadrant pain, right-sided abdominal pain | Mesto bola je poseban simptom |
| arm weakness | limb weakness | Preopšte |
| leg weakness | limb weakness | Preopšte |
| leg swelling | edema, limb edema | Preopšte |
| leg cramp | muscle cramp | Preopšte |
| backache | low backache, low back pain, lower back pain, lumbago | Donji deo leđa je poseban simptom |
| blurred vision | vision distortion | Izobličen vid nije zamućen vid |
| bloody diarrhea | bloody stool, blood in stool | Krv u stolici ne mora da bude proliv |
| cough | wet cough, productive cough, cough with phlegm | Vlažan kašalj je poseban simptom |
| drowsiness | hypersomnia | Hipersomnija je poremećaj spavanja |
| urinary frequency | polyuria | Poliurija je velika količina mokraće, a ne učestalost |
| pleuritic chest pain | chest pain | Izgubljeno je da bol zavisi od disanja |
| loss of balance | balance symptom | Naziv kategorije |
| right lower quadrant abdominal pain | abdominal pain, lower abdominal pain | Izgubljeno je mesto bola |
| rash | dermatitis | Dermatitis je dijagnoza |
| lymphadenopathy | painful lymph node, tender lymph node | Bol čvorova je poseban simptom |
| early satiety | abdominal fullness | Punoća nije isto što i rana sitost |

### Dodaje se

| Tačan odgovor | Novi izrazi |
|---|---|
| abnormality of gait | gait difficulty |
| rash | red patch, erythematous patch, erythematous patches, red spots |
| pharynx inflammation | pharyngeal burning |
| leg swelling | lower extremity edema |
| blister | skin blister |
| bruise | skin bruising |
| paresthesia | tingling sensation in arms |
| hypoesthesia | numbness in arms |
| abdominal pain | burning abdominal pain, abdominal burning pain |
| right upper quadrant abdominal pain | right-sided rib pain |
| fever | low-grade fever, mild fever |
| stiff neck | limited neck mobility, limited neck flexion, neck immobility |
| chills | shakes, shaking, trembling |
| poor wound healing | abnormal wound healing, non-healing wound, nonhealing wound |
| wound discharge | oozing wound, wound oozing, wound exudate |
| low backache | lower back pain, lumbago |

Dodaju se i zvanični sinonimi iz ontologije koji su nedostajali: painful urine discharge (dysuria), gas production (flatulence), haematemesis (hematemesis), low back pain (low backache), melaena (melena), sleep hyperhidrosis (night sweats), nycturia (nocturia).

### Zvanični sinonimi koji se ne priznaju

| Izraz u ontologiji | Zašto se ne priznaje |
|---|---|
| bacterial gastroenteritis | Bolest, a ne proliv |
| fecal incontinence | Nekontrolisana stolica, a ne proliv |
| incontinence of feces | Isto |
| inconsolability | Neutešnost, a ne razdražljivost |
| difficult urine discharge | Otežano, a ne bolno mokrenje |

### Posebni simptomi u ontologiji koji se priznaju kao isti

Ontologija za neke tegobe ima više naziva sa istim ili veoma sličnim značenjem. Predlažem da se priznaju jedni umesto drugih, a kod temperature i drugih oznaka jačine da se jačina ne ocenjuje kada je pacijent nije naveo.

| Simptom | Priznaje se i |
|---|---|
| abdominal cramp | severe abdominal cramp |
| abdominal mass | abdominal lump |
| bloating | abdominal distention |
| bloody stool | bloody diarrhea, hematochezia |
| bradycardia | slow pulse |
| chest pain | pleuritic chest pain |
| chills | shakes |
| concentration difficulty | inability to concentrate |
| diaphoresis | sweaty |
| dizziness | giddiness |
| dyspnea | breathing problems |
| epistaxis | nasal bleeding |
| facial paralysis | facial weakness |
| fatigue | exhaustion, extreme exhaustion, extreme fatigue, tiredness, weariness |
| fever | high fever, low-grade fever, mild fever |
| hair loss | hair shedding |
| hemoptysis | bloody sputum, cough with bloody sputum |
| high fever | hyperpyrexia, very high fever |
| hoarseness | hoarse voice |
| insomnia | sleep disturbance |
| lesions in mouth | mouth sore |
| loss of appetite | anorexia, decreased appetite |
| loss of consciousness | syncope |
| lymphadenopathy | cervical lymphadenopathy, enlargement of lymph nodes, lymph gland swelling |
| memory loss | memory impairment |
| muscle pain | muscle ache, muscle soreness |
| nasal congestion | congestion |
| orthopnea | inability to lie flat |
| palpitation | tachycardia |
| pharynx inflammation | throat pain |
| photophobia | light sensitivity |
| poor wound healing | abnormal wound healing |
| rhinorrhea | nasal discharge |
| seizure | convulsion |
| skin peeling | skin desquamation |
| slurred speech | dysarthria |
| thirst | polydipsia |
| weakness | asthenia |
