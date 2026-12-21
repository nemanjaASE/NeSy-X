"""Read-only access to the knowledge graph (Neo4j) for disease inference.

Every query runs in a managed read transaction, which the driver retries on
transient errors. The scoring rules themselves live in
:mod:`shared.inference.scoring`.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from ..files import sha256_file
from .scoring import validate_min_match

HAS_SYMPTOM = "http://purl.obolibrary.org/obo/RO_0002452"
QUERY_PATH = Path(__file__).resolve().parent / "queries" / "disease-inference.cyp"

SYMPTOM_LINKS_QUERY = (
    "UNWIND $uris AS uri "
    "MATCH (s:Symptom {uri: uri}) "
    "OPTIONAL MATCH (d:Disease)-[r:n4sch__SCO_RESTRICTION]->(s) WHERE r.onPropertyURI = $has_symptom "
    "RETURN uri, count(DISTINCT d) AS diseases"
)
SYMPTOM_WEIGHTS_QUERY = (
    "UNWIND $uris AS uri "
    "MATCH (s:Symptom {uri: uri}) "
    "RETURN uri, s.n4sch__label[0] AS label, s.weight AS weight"
)


def read(session, query: str, **parameters) -> list[dict]:
    """Run a read-only query in a managed read transaction and return dictionaries.

    Objects without ``execute_read`` (for example test doubles) are queried directly.
    """
    def work(tx):
        return [record.data() for record in tx.run(query, **parameters)]

    execute_read = getattr(session, "execute_read", None)
    return execute_read(work) if execute_read is not None else work(session)


def load_query() -> str:
    """Return the Cypher query used by the pipeline."""
    return QUERY_PATH.read_text(encoding="utf-8")


def query_sha256() -> str:
    """Fingerprint the exact bytes of the pipeline query file."""
    return sha256_file(QUERY_PATH)


def run_cypher(session, present_labels: Iterable[str], absent_labels: Iterable[str], *,
               min_match: int, query: str | None = None) -> list[dict]:
    """Run the pipeline query and return its records as dictionaries.

    Symptoms are matched by ontology label, as in the current pipeline interface.
    Record order follows the query (decreasing normalized score); the order of
    equal scores is not defined by the query.
    """
    return read(session, query or load_query(), has_symptom=HAS_SYMPTOM,
                present_symptoms=list(present_labels), absent_symptoms=list(absent_labels),
                min_match=validate_min_match(min_match))


def symptom_disease_counts(session, uris: Iterable[str]) -> dict[str, int]:
    """Return how many diseases each symptom concept is linked to through ``has_symptom``.

    A count of 0 means the symptom can never contribute to a disease's score.
    Raises ValueError when a URI is not a Symptom node in the graph.
    """
    uris = sorted(set(uris))
    if not uris:
        return {}
    rows = read(session, SYMPTOM_LINKS_QUERY, uris=uris, has_symptom=HAS_SYMPTOM)
    counts = {row["uri"]: int(row["diseases"]) for row in rows}
    _require_all_found(uris, counts)
    return counts


def symptom_weights(session, uris: Iterable[str]) -> dict[str, float | None]:
    """Return the IC weight of each symptom concept, keyed by its ontology label.

    ``None`` means the symptom has no weight (it counts as 0 in the score).
    Raises ValueError when a URI is not a Symptom node in the graph.
    """
    uris = sorted(set(uris))
    if not uris:
        return {}
    rows = sorted(read(session, SYMPTOM_WEIGHTS_QUERY, uris=uris), key=lambda row: row["uri"])
    _require_all_found(uris, {row["uri"] for row in rows})
    return {row["label"]: row["weight"] for row in rows}


def _require_all_found(requested: list[str], found) -> None:
    missing = [uri for uri in requested if uri not in found]
    if missing:
        raise ValueError(f"Symptom URIs not found in the graph: {missing}")
