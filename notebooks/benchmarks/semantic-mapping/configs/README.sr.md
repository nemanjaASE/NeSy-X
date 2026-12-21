# Konfiguracije modela

[English](README.md) | **Srpski**

[Nazad na semantičko mapiranje](../README.sr.md)

U notebooku 01 postavi `CONFIG_NAME` na naziv jednog JSON fajla, bez ekstenzije.

| Konfiguracija | Model | Prefiks ulaza / ontološkog naziva | Namena |
|---|---|---|---|
| `e5-large-baseline` | intfloat/multilingual-e5-large | prazan / prazan | Ponavljanje prethodnog postupka kodiranja izvornog teksta. |
| `e5-large-query` | ista fiksirana revizija E5 modela | `query: ` / `query: ` | Priprema teksta za simetrično poređenje sličnosti koju preporučuje autor modela. |
| `minilm` | sentence-transformers/all-MiniLM-L6-v2 | prazan / prazan | Drugi lokalni embedding model za poređenje. |
| `pubmedbert` | NeuML/pubmedbert-base-embeddings | prazan / prazan | Biomedicinski embedding model; koristi ograničenje od 512 tokena koje je podesio autor. |
| `sapbert-xlmr-cls` | cambridgeltl/SapBERT-UMLS-2020AB-all-lang-from-XLMR | prazan / prazan | Embedding model za biomedicinske pojmove, sa eksplicitnim CLS poolingom. |
| `harrier-0-6b` | microsoft/harrier-oss-v1-0.6b | instrukcija zadatka / prazan | Višejezični opšti model iz 2026. (MIT licenca); last-token pooling. |

`model_revision` određuje tačan commit repozitorijuma pomoću njegovog punog identifikatora. E5 koristi reviziju pronađenu u postojećem lokalnom kešu korisnika; fiksirane revizije MiniLM, PubMedBERT i SapBERT modela proverene su u njihovim javnim repozitorijumima. Sam naziv modela nije dovoljan za pouzdano beleženje njegovog porekla i verzije.

`batch_size` određuje veličinu grupa tekstova pri kodiranju modelom, dok `mapping_batch_size` određuje veličinu spoljašnjih grupa izraza pri mapiranju. `max_seq_length` se izričito primenjuje. Prefiksi se dodaju tekstu koji se kodira, a originalni izrazi ostaju sačuvani u rezultatu. Podrazumevani prompt modela isključuje se kada je konfigurisan eksplicitan prefiks, uključujući prazan prefiks. `normalize_embeddings=False` ne uklanja normalizaciju ugrađenu u sam model. Cosine similarity i dalje normalizuje vektore koje poredi.

Sve konfiguracije koriste prag 0.90. To je referentno podešavanje, a ne tvrdnja da je taj prag optimalan za svaki model. Notebook 02 bira pragove na razvojnim podacima i ne prepisuje ove konfiguracione fajlove.

Za novi model napravi novu konfiguraciju sa jedinstvenim nazivom, proverenom revizijom i načinom kodiranja koji preporučuje autor modela. Pokreni notebook 01 iz sveže restartovanog kernela. Model mora biti kompatibilan sa lokalnim SentenceTransformer interfejsom za embeddinge tekstova; samo dodavanje konfiguracije ne omogućava korišćenje nepovezanih generativnih modela ili modela dostupnih isključivo preko API-ja.

Harrier je treniran sa instrukcijom zadatka od jedne rečenice na strani upita, a bez instrukcije na strani dokumenata. Zato prefiks ulaza navodi zadatak („Given a symptom expression, retrieve the symptom concept with the same meaning“), a nazivi iz kataloga kodiraju se bez prefiksa. Instrukcija je određena pre prvog pokretanja i ne podešava se prema rezultatima benchmarka. Revizija `f9b9dc8d367d443f2479d27aa5d8d2850c0774ee` pročitana je iz javnog repozitorijuma 21. 12. 2026; moduli samog modela primenjuju last-token pooling i L2 normalizaciju.

Reference: [uputstvo za E5 model](https://huggingface.co/intfloat/multilingual-e5-large#faq), [opis MiniLM modela](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), [opis PubMedBERT modela](https://huggingface.co/NeuML/pubmedbert-base-embeddings), [opis Harrier modela](https://huggingface.co/microsoft/harrier-oss-v1-0.6b).

## Eksplicitni pooling i SapBERT

`pooling` je opciono polje. Kada nije navedeno ili ima vrednost `"model_default"`,
ostaje postojeći način učitavanja preko SentenceTransformer biblioteke.
Vrednost `"cls"` izričito bira vektor prvog tokena iz poslednjeg sloja transformera,
pre dodatnog pooler sloja. Koristi se samo kada autor modela preporučuje takav
embedding. Postojeće konfiguracije i njihovi hash identifikatori nisu izmenjeni.

SapBERT konfiguracija vezuje model, tokenizer i arhitekturu za istu reviziju:
`47b6bd041ba61311584bb2494edfda5c7d9b719f`. Oba prefiksa su prazna.
`max_seq_length=512` prati ograničenje tokenizera ove verzije modela; 25 tokena
iz primera u dokumentaciji nije maksimalna dužina koju arhitektura podržava.
Tekstovi se dopunjuju do dužine najdužeg ulaza u konkretnoj grupi za kodiranje.
`normalize_embeddings=false` ne normalizuje CLS vektore tokom kodiranja, ali
se pri poređenju i dalje računa cosine similarity.

Za tokenizer su potrebni i paketi `sentencepiece` i `protobuf`. Njihove verzije
su fiksirane u fajlovima `pyproject.toml` i `uv.lock` u folderu `notebooks`.
Na drugom računaru komanda `uv sync --locked` iz tog foldera instalira
zabeleženo okruženje.

1. Restartuj kernel u notebooku 01 i postavi `CONFIG_NAME = "sapbert-xlmr-cls"`.
   Za prvo preuzimanje ostavi `LOCAL_FILES_ONLY = False`, pa pokreni notebook.
2. U notebooku 02 izaberi istu konfiguraciju za izbor praga na development delu
   skupa. Početni prag 0.90 služi samo kao fiksna referentna vrednost.
3. Posle čuvanja rezultata i analize praga, dodaj `"sapbert-xlmr-cls"` u
   `CONFIG_NAMES` u notebooku 03 da ga uključiš u poređenje.

Sve konfiguracije koriste iste primere, katalog kandidata i podelu po pojmovima.
Bolje pronalaženje sinonima je hipoteza koju proveravamo, a ne unapred poznat
rezultat. Primeri na engleskom sami ne potvrđuju kvalitet višejezičnog mapiranja.

Izvori: [opis SapBERT modela](https://huggingface.co/cambridgeltl/SapBERT-UMLS-2020AB-all-lang-from-XLMR),
[konfiguracija tokenizera u fiksiranoj reviziji](https://huggingface.co/cambridgeltl/SapBERT-UMLS-2020AB-all-lang-from-XLMR/blob/47b6bd041ba61311584bb2494edfda5c7d9b719f/tokenizer_config.json),
[rad o višejezičnom SapBERT modelu](https://aclanthology.org/2021.acl-short.72/).
