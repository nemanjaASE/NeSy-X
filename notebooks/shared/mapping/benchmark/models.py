"""Load pinned embedding models and produce ontology-mapping predictions."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Literal, cast

import numpy as np

from .types import BenchmarkCase, BenchmarkConfig, JsonObject, OntologyEntry, Prediction
from ..matching import encode_texts, map_findings, validate_vectors

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer


def encoding_options(
    config: BenchmarkConfig, role: Literal["input", "ontology"]
) -> JsonObject:
    """Return the prefix, normalization, and batch settings for one text role.

    ``role`` selects the ``input_prefix`` or ``ontology_prefix`` field of an
    already validated configuration. The returned options are passed directly
    to the shared text encoder.
    """
    return {
        "prefix": config[f"{role}_prefix"],
        "normalize_embeddings": config["normalize_embeddings"],
        "batch_size": config["batch_size"],
    }


def create_model(
    config: BenchmarkConfig, *, local_files_only: bool = False, device: str | None = None
) -> SentenceTransformer:
    """Load the configured model revision and set its maximum input length.

    Parameters
    ----------
    config : dict
        Validated model identity, sequence length, and optional pooling policy.
    local_files_only : bool, optional
        Require cached model files when true. Otherwise downloads are allowed.
    device : str or None, optional
        Device passed to SentenceTransformer, such as ``"cpu"`` or ``"cuda"``.
        ``None`` delegates device selection to the library.

    Returns
    -------
    SentenceTransformer
        Loaded model instance with ``max_seq_length`` set from the config.

    Notes
    -----
    Model loading may access the network and allocate CPU/GPU memory. Remote
    repository code is disabled. Loading errors propagate from the library.
    The library is imported here so scoring saved predictions does not require
    loading the transformer stack. No model training is performed.

    ``pooling="model_default"`` (also used when the field is absent) retains
    SentenceTransformer's repository-defined modules or library fallback.
    ``pooling="cls"`` explicitly builds a Transformer followed by CLS-only
    pooling. It returns the first token's final hidden state, not a mean
    over tokens or the transformer's ``pooler_output``. Use this override
    only when it matches the model author's intended embedding policy.
    """
    from sentence_transformers import SentenceTransformer

    pooling = config.get("pooling", "model_default")
    if pooling == "model_default":
        model = SentenceTransformer(
            config["model_name"],
            revision=config["model_revision"],
            local_files_only=local_files_only,
            device=device,
            trust_remote_code=False,
        )
    elif pooling == "cls":
        from sentence_transformers.models import Pooling, Transformer

        # Pin weights, tokenizer, and architecture to the same repository revision.
        loading_options = {
            "revision": config["model_revision"],
            "local_files_only": local_files_only,
            "trust_remote_code": False,
        }
        transformer = Transformer(
            config["model_name"],
            max_seq_length=config["max_seq_length"],
            model_args=dict(loading_options),
            tokenizer_args=dict(loading_options),
            config_args=dict(loading_options),
        )
        # Use the final hidden state of the first token, before any pooler head.
        cls_pooling = Pooling(
            transformer.get_word_embedding_dimension(), pooling_mode="cls"
        )
        model = SentenceTransformer(modules=[transformer, cls_pooling], device=device)
    else:
        raise ValueError("pooling must be either 'model_default' or 'cls'.")
    model.max_seq_length = config["max_seq_length"]
    return model


def encode_catalogue(
    model: SentenceTransformer, ontology: list[OntologyEntry], config: BenchmarkConfig
) -> np.ndarray:
    """Encode ontology labels in catalogue order using the configured policy.

    Parameters
    ----------
    model : SentenceTransformer
        Model instance also used to encode benchmark inputs.
    ontology : list of dict
        Validated catalogue rows containing ``uri`` and ``label``.
    config : dict
        Encoding configuration, including the ontology prefix.

    Returns
    -------
    numpy.ndarray
        Finite, non-zero embedding rows with shape
        ``(len(ontology), embedding_dimension)`` in catalogue order.

    Raises
    ------
    ValueError
        If the text policy or generated embedding matrix is invalid.

    Notes
    -----
    Embeddings are computed from labels for the current model; stored Neo4j
    vectors are not used. Disabling explicit normalization does not remove
    normalization that is part of the model architecture.
    """
    # One matrix per run, generated by the same model object used for inputs.
    return validate_vectors(
        encode_texts(
            [r["label"] for r in ontology],
            model=model,
            **encoding_options(config, "ontology"),
        ),
        len(ontology),
        "Ontology",
    )


def predict_cases(
    model: SentenceTransformer,
    ontology: list[OntologyEntry],
    vectors: np.ndarray,
    cases: list[BenchmarkCase],
    config: BenchmarkConfig,
    *,
    progress: Callable[[str], object] | None = print,
) -> list[Prediction]:
    """Map each benchmark expression to its highest-scoring catalogue entry.

    Parameters
    ----------
    model : SentenceTransformer
        The same model instance used to encode the catalogue.
    ontology : list of dict
        Candidate URI/label pairs in the order of ``vectors``.
    vectors : numpy.ndarray
        Catalogue embeddings, with one row per ontology entry.
    cases : list of dict
        Input cases in dataset order. Reference answers do not guide mapping.
    config : dict
        Encoding settings, acceptance threshold, and mapping batch size.
    progress : callable or None, optional
        Receives a progress message after each mapping batch. Pass ``None``
        to suppress messages.

    Returns
    -------
    list of dict
        One prediction per input case, in the same order. Each record contains
        the original expression, best candidate label/URI, cosine similarity,
        and threshold acceptance decision, applied cutoff, ranked candidates
        and mapping margin. Alternatives remain available after abstention.

    Notes
    -----
    Mapping batches control the number of inputs compared at a time; encoder
    batches control text encoding. Every input is compared with all catalogue
    candidates. No polarity field or reference-based correctness is added.
    Encoder, vector-validation, and progress-callback errors propagate.
    """
    predictions = []
    size = config["mapping_batch_size"]
    for start in range(0, len(cases), size):
        batch = [
            {"input_symptom": c["input_text"]} for c in cases[start : start + size]
        ]
        predictions.extend(
            map_findings(
                batch,
                model=model,
                onto_uris=[r["uri"] for r in ontology],
                onto_labels=[r["label"] for r in ontology],
                onto_vectors=vectors,
                threshold=config["threshold"],
                top_k=config.get("top_k", 5),
                encoding=encoding_options(config, "input"),
            )
        )
        if progress:
            progress(
                f"Mapped {min(start + size, len(cases))}/{len(cases)} expressions."
            )
    return cast(list[Prediction], predictions)
