"""JSON files, fingerprints and run identifiers shared by the pipeline and all benchmarks."""

from __future__ import annotations

import hashlib
import json
import uuid
from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .paths import SHARED_DIR


def sha256_bytes(data: bytes) -> str:
    """Return the hexadecimal SHA-256 digest of the supplied bytes."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    """Return the SHA-256 digest of a file's exact bytes."""
    return sha256_bytes(Path(path).read_bytes())


def read_json(path: str | Path) -> Any:
    """Read JSON from a UTF-8 file, accepting an optional byte-order mark.

    File-system and JSON decoding errors propagate to the caller.
    """
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def json_hash(value: Any) -> str:
    """Hash a deterministic JSON serialization of a JSON-compatible value.

    Object keys are sorted and insignificant whitespace is omitted. List order
    remains significant. Unlike a file fingerprint, this digest is independent
    of the original JSON file's indentation. Non-finite numbers are rejected.
    """
    return sha256_bytes(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    )


def write_json(path: str | Path, value: Any) -> None:
    """Write indented UTF-8 JSON, creating missing parent directories.

    The target file is overwritten if it exists; callers that must not replace
    an earlier result check for it first. Non-finite numbers are rejected rather
    than written as non-standard JSON.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def export_id() -> str:
    """Create an export identifier from UTC time and a random UUID suffix.

    The format is ``YYYYMMDDTHHMMSSZ-xxxxxxxx``. This is an export identifier,
    not a patient identifier or evidence of an independent experimental run.
    """
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]


def fingerprint_sources(relative_paths: Iterable[str]) -> dict[str, str]:
    """Fingerprint source files, given relative to ``shared/``, for experiment provenance."""
    return {name: sha256_file(SHARED_DIR / name) for name in relative_paths}
