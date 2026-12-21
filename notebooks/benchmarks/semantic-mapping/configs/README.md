# Model configurations

**English** | [Srpski](README.sr.md)

[Back to semantic mapping](../README.md)

Select one JSON filename (without its extension) as `CONFIG_NAME` in notebook 01.

| Configuration | Model | Input / ontology prefix | Purpose |
|---|---|---|---|
| `e5-large-baseline` | intfloat/multilingual-e5-large | empty / empty | Reproduce the previous raw-text policy. |
| `e5-large-query` | same pinned E5 revision | `query: ` / `query: ` | Symmetric similarity preprocessing recommended by the author. |
| `minilm` | sentence-transformers/all-MiniLM-L6-v2 | empty / empty | A second local embedding model. |
| `pubmedbert` | NeuML/pubmedbert-base-embeddings | empty / empty | Biomedical sentence embeddings; uses the author's 512-token limit. |
| `sapbert-xlmr-cls` | cambridgeltl/SapBERT-UMLS-2020AB-all-lang-from-XLMR | empty / empty | Biomedical concept embeddings with explicit CLS pooling. |
| `harrier-0-6b` | microsoft/harrier-oss-v1-0.6b | task instruction / empty | Multilingual general-purpose model from 2026 (MIT licence); last-token pooling. |

`model_revision` pins a complete repository commit. E5 uses the revision found in the user's existing local cache; MiniLM, PubMedBERT, and SapBERT revisions were verified against their public repositories. The model name alone is insufficient provenance.

`batch_size` controls model encoding batches; `mapping_batch_size` controls outer mapping batches. `max_seq_length` is applied explicitly. Prefixes are added to the encoded text while original expressions remain in the result. A hidden model default prompt is disabled when an explicit prefix (including an empty one) is configured. `normalize_embeddings=False` leaves any normalization built into the model intact. Cosine similarity still normalizes its operands.

All configurations use threshold 0.90. This is a reference operating point, not an assertion that the threshold is optimal for every model. Notebook 02 selects thresholds on development data and does not rewrite these files.

For a new model, create a new configuration with a unique name, a verified revision, and the author's encoding policy. Run notebook 01 from a fresh kernel. The model must be compatible with SentenceTransformer's local sentence-embedding interface; adding a configuration does not make unrelated API-only or generative models compatible.

Harrier is trained with a one-sentence task instruction on the query side and none on the document side. The input prefix therefore states the task ("Given a symptom expression, retrieve the symptom concept with the same meaning"); catalogue labels are encoded without a prefix. The instruction was fixed before the first run and is not tuned on benchmark results. The revision `f9b9dc8d367d443f2479d27aa5d8d2850c0774ee` was read from the public repository on 2026-12-21; the model's own modules apply last-token pooling and L2 normalization.

References: [E5 model instructions](https://huggingface.co/intfloat/multilingual-e5-large#faq), [MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), [PubMedBERT model card](https://huggingface.co/NeuML/pubmedbert-base-embeddings), [Harrier model card](https://huggingface.co/microsoft/harrier-oss-v1-0.6b).

## Explicit pooling and SapBERT

`pooling` is optional. Omitting it or setting `"model_default"` preserves the
existing SentenceTransformer loading policy. Setting `"cls"` constructs the
transformer with CLS-only pooling: the final hidden state of the first token,
before the pooler head. Use it only for models whose authors recommend this
representation. Existing configurations and their hashes are unchanged.

The SapBERT configuration pins the model, tokenizer, and architecture to
`47b6bd041ba61311584bb2494edfda5c7d9b719f`. Both prefixes are empty.
`max_seq_length=512` follows this checkpoint's tokenizer limit; the model card's
25-token code example is not the architectural limit. Inputs are dynamically
padded within each batch. `normalize_embeddings=false` leaves CLS vectors
unnormalized at encoding; retrieval still uses cosine similarity.

The tokenizer also requires `sentencepiece` and `protobuf`. Both are pinned
in the notebooks' `pyproject.toml` and `uv.lock`; `uv sync --locked` from
the `notebooks` directory installs the recorded environment on another machine.

1. Restart the kernel in notebook 01 and set `CONFIG_NAME = "sapbert-xlmr-cls"`.
   Keep `LOCAL_FILES_ONLY = False` for the first download, then run the notebook.
2. In notebook 02, select the same configuration to choose its threshold on the
   development partition. The initial 0.90 is only a fixed reference policy.
3. After the run and threshold analysis are saved, add `"sapbert-xlmr-cls"` to
   `CONFIG_NAMES` in notebook 03 to include it in the comparison.

The same input cases, candidate catalogue, and concept split are used for every
configuration. Stronger synonym retrieval is a hypothesis to test, not an
assumed result. English examples alone do not establish multilingual quality.

Sources: [SapBERT model card](https://huggingface.co/cambridgeltl/SapBERT-UMLS-2020AB-all-lang-from-XLMR),
[pinned tokenizer configuration](https://huggingface.co/cambridgeltl/SapBERT-UMLS-2020AB-all-lang-from-XLMR/blob/47b6bd041ba61311584bb2494edfda5c7d9b719f/tokenizer_config.json),
[cross-lingual SapBERT paper](https://aclanthology.org/2021.acl-short.72/).
