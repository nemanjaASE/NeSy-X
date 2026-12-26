# Model configurations

**English** | [Srpski](README.sr.md) · [Back to semantic mapping](../README.md)

Write one of these names as `CONFIG_NAME` in notebooks 01 and 02.

| Configuration | Model | Why it is included |
|---|---|---|
| `e5-large-baseline` | [multilingual-e5-large](https://huggingface.co/intfloat/multilingual-e5-large) | Used in the pipeline |
| `e5-large-query` | The same, with the prefix `query: ` | Prefix recommended by the authors |
| `minilm` | [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) | Small general model |
| `pubmedbert` | [pubmedbert-base-embeddings](https://huggingface.co/NeuML/pubmedbert-base-embeddings) | Biomedical texts |
| `sapbert-xlmr-cls` | [SapBERT XLM-R](https://huggingface.co/cambridgeltl/SapBERT-UMLS-2020AB-all-lang-from-XLMR) | Biomedical terms and synonyms |
| `harrier-0-6b` | [harrier-oss-v1-0.6b](https://huggingface.co/microsoft/harrier-oss-v1-0.6b) | Newer general model (2026), with a one-sentence task instruction |

- Every file gives the exact model version, so results can be repeated.
- All configurations start with the threshold 0.90. Notebook 02 chooses a threshold for each model and does not change
  these files.
- SapBERT uses only the first token (`"pooling": "cls"`), as its authors recommend.
- To add a model, copy a file, give it a new name and version, and add the name to `CONFIG_NAMES` in notebook 03.
