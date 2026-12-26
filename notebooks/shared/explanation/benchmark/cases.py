"""Loading of the frozen explanation cases."""

from __future__ import annotations

from pathlib import Path

from ...files import read_json, sha256_file

PARTS = {"selection": "Model selection set", "reading": "Reading set"}
DISEASES_FILE = "disease-names.json"
MANIFEST_FILE = "dataset-manifest.json"


def load_cases(datasets_dir: str | Path, part: str) -> tuple[list[dict], list[str], dict]:
    """Return the cases of one part, the names of all diseases in the knowledge graph and the manifest.

    Raises ValueError for an unknown part or when a file differs from its
    fingerprint in the manifest.
    """
    if part not in PARTS:
        raise ValueError(f"The part must be one of {tuple(PARTS)}.")
    folder = Path(datasets_dir)
    manifest = read_json(folder / MANIFEST_FILE)
    return _verified(folder, f"{part}-cases.json", manifest), _verified(folder, DISEASES_FILE, manifest), manifest


def _verified(folder: Path, name: str, manifest: dict):
    if sha256_file(folder / name) != manifest["files"][name]:
        raise ValueError(f"{name} differs from the fingerprint in {MANIFEST_FILE}.")
    return read_json(folder / name)
