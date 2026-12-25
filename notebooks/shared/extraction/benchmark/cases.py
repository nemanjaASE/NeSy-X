"""Loading of the frozen benchmark cases and accepted terms."""

from __future__ import annotations

from pathlib import Path

from ...files import read_json, sha256_file

PARTS = {"selection": "Model selection set", "evaluation": "Final evaluation set"}


def load_cases(datasets_dir: str | Path, part: str) -> tuple[list[dict], dict[str, list[str]], dict]:
    """Return the cases of one part, the accepted terms and the manifest.

    Raises ValueError for an unknown part or when a file differs from its
    fingerprint in the manifest.
    """
    if part not in PARTS:
        raise ValueError(f"The part must be one of {tuple(PARTS)}.")
    folder = Path(datasets_dir)
    manifest = read_json(folder / "dataset-manifest.json")
    return (_verified(folder, f"{part}-cases.json", manifest), _verified(folder, "accepted-terms.json", manifest),
            manifest)


def _verified(folder: Path, name: str, manifest: dict):
    if sha256_file(folder / name) != manifest["files"][name]:
        raise ValueError(f"{name} differs from the fingerprint in dataset-manifest.json.")
    return read_json(folder / name)
