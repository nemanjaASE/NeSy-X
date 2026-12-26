# Konfiguracije modela

[English](README.md) | **Srpski** · [Nazad na semantičko mapiranje](../README.sr.md)

Jedan od ovih naziva upisuje se kao `CONFIG_NAME` u notebookove 01 i 02.

| Konfiguracija | Model | Zašto je uključen |
|---|---|---|
| `e5-large-baseline` | [multilingual-e5-large](https://huggingface.co/intfloat/multilingual-e5-large) | Koristi se u pipeline-u |
| `e5-large-query` | Isti, sa prefiksom `query: ` | Prefiks preporučuju autori |
| `minilm` | [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) | Mali opšti model |
| `pubmedbert` | [pubmedbert-base-embeddings](https://huggingface.co/NeuML/pubmedbert-base-embeddings) | Biomedicinski tekstovi |
| `sapbert-xlmr-cls` | [SapBERT XLM-R](https://huggingface.co/cambridgeltl/SapBERT-UMLS-2020AB-all-lang-from-XLMR) | Biomedicinski pojmovi i sinonimi |
| `harrier-0-6b` | [harrier-oss-v1-0.6b](https://huggingface.co/microsoft/harrier-oss-v1-0.6b) | Noviji opšti model (2026), sa uputstvom od jedne rečenice |

- Svaki fajl navodi tačnu verziju modela, pa rezultati mogu da se ponove.
- Sve konfiguracije počinju sa pragom 0,90. Notebook 02 bira prag za svaki model i ne menja ove fajlove.
- SapBERT koristi samo prvi token (`"pooling": "cls"`), kako preporučuju njegovi autori.
- Novi model se dodaje tako što se kopira jedan fajl, upišu novi naziv i verzija, a naziv doda u `CONFIG_NAMES` u
  notebooku 03.
