# Izrazi iz odgovora LLM-a za test mapiranja (02)

Ovo je 71 izraz koji je Gemma 4 12B napisala za 160 tekstova iz skupa za izbor modela, a kojih
nema u testu mapiranja. Za svaki je predložen jedan simptom iz ontologije SYMP.

**Kako su određeni odgovori**

1. Gleda se samo značenje izraza, bez teksta pacijenta, jer ni mapiranje ne vidi tekst.
2. Jačina i deo tela se zanemaruju kada ontologija nema precizniji pojam (*arm rash* je *rash*).
3. Isto značenje dobija istu oznaku kao u postojećem skupu.
4. **nema** znači da u ontologiji ne postoji odgovarajući simptom i da mapiranje treba da odbije izraz.

Predloge je napisao AI asistent pre pokretanja mapiranja na ovim izrazima.

## A. Pregledaj pažljivo (18)

| # | Izraz | Predlog | Zašto je sporno |
|---:|---|---|---|
| A1 | abdominal bulge | abdominal mass | Ontologija ima i „abdominal lump“ i „abdominal swelling“. |
| A2 | abdominal churning | abdominal discomfort | Najbliži pojam; nije bol. |
| A3 | abnormal urine color | **nema** | Postoji samo „dark urine“, što je uže značenje. |
| A4 | burning chest pain | chest pain | Može da znači i gorušicu („pyrosis“). |
| A5 | burning sensation in eyes | **nema** | Postoje „sore eyes“ i „inflamed eyes“, ali ne znače isto. |
| A6 | eye burning | **nema** | Isto kao prethodni. |
| A7 | dry throat | **nema** | Postoje samo „dry mouth“ i „throat pain“. |
| A8 | dysphasia | aphasia | Naziv poremećaja govora; ne mešati sa „dysphagia“ (otežano gutanje). |
| A9 | green phlegm | abnormal sputum | Ontologija ima i opštije „phlegm“ i „sputum“. |
| A10 | heavy head | **nema** | „Head pressing“ i „lightheadedness“ ne znače isto. |
| A11 | joint swelling | **nema** | Postoje „joint inflammation“ i „joint pain“, ali otok nije isto. |
| A12 | limited head mobility | stiff neck | Glava se ne pomera zbog vrata; može i „nema“. |
| A13 | mouth pain | pain | Nema bola u ustima, pa ostaje opšti „pain“. |
| A14 | mouth ulcer | lesions in mouth | Može i „apthous ulcer“ (afta), ali to je uže. |
| A15 | near-syncope | lightheadedness | Osećaj pred nesvesticu; „syncope“ je sama nesvestica. |
| A16 | odynophagia | **nema** | Bolno gutanje; „dysphagia“ je otežano, a „throat pain“ šire. |
| A17 | skin wound | **nema** | Postoji samo loše zarastanje ili curenje rane. |
| A18 | teeth chattering | chills | Znak drhtavice; može i „nema“. |

## B. Jasni slučajevi (53)

| # | Izraz | Predlog |
|---:|---|---|
| B1 | arm rash | rash |
| B2 | bilious vomiting | vomiting |
| B3 | black stool | melena |
| B4 | bleeding gums | gum bleeding |
| B5 | blurry vision | blurred vision |
| B6 | burning abdominal pain | abdominal pain |
| B7 | burning throat | throat pain |
| B8 | calf cramp | leg cramp |
| B9 | chest rash | rash |
| B10 | cyanosis of lips | cyanosis |
| B11 | depressed mood | depression |
| B12 | difficulty concentrating | concentration difficulty |
| B13 | erythematous patches on arms | rash |
| B14 | erythematous patches on legs | rash |
| B15 | food poisoning | **nema** |
| B16 | gait difficulty | abnormality of gait |
| B17 | gait disturbance | abnormality of gait |
| B18 | hand tremor | tremor |
| B19 | hiccup | hiccough |
| B20 | hiccups | hiccough |
| B21 | imbalance | loss of balance |
| B22 | impaired arm elevation | **nema** |
| B23 | inability to tolerate oral intake | **nema** |
| B24 | intestinal cramp | abdominal cramp |
| B25 | itchy rash | rash |
| B26 | leg edema | leg swelling |
| B27 | limited neck mobility | stiff neck |
| B28 | localized pain | pain |
| B29 | lower back pain | low backache |
| B30 | lower right abdominal pain | right lower quadrant abdominal pain |
| B31 | mucoid diarrhea | diarrhea |
| B32 | neck lymphadenopathy | cervical lymphadenopathy |
| B33 | nocturnal cough | cough |
| B34 | non-healing wound | poor wound healing |
| B35 | numb feet | hypoesthesia |
| B36 | numbness of arms | hypoesthesia |
| B37 | oozing wound | wound discharge |
| B38 | orthostatic dizziness | dizziness |
| B39 | paresthesia in fingers | paresthesia |
| B40 | paresthesia of arms | paresthesia |
| B41 | red patches | rash |
| B42 | red spots | rash |
| B43 | retrosternal burning | pyrosis |
| B44 | right upper quadrant pain | right upper quadrant abdominal pain |
| B45 | severe abdominal pain | abdominal pain |
| B46 | severe constipation | constipation |
| B47 | severe ear pain | earache |
| B48 | shaking | shakes |
| B49 | sharp back pain | backache |
| B50 | sharp chest pain | chest pain |
| B51 | sleep difficulty | sleep disturbance |
| B52 | swollen lymph nodes | enlargement of lymph nodes |
| B53 | watery diarrhea | diarrhea |
