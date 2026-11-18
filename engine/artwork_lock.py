"""Byte-level locks for selected illustrations used in ABC PDFs.

An image generator cannot guarantee identical pixels from the same prompt.
This module guarantees that PDF code will reject a changed selected image.
"""

import hashlib
import json
from pathlib import Path

from PIL import Image

REPOSITORY = Path(__file__).resolve().parents[1]
LOCK_FILE = REPOSITORY / "config/artwork_locks.json"


class ArtworkChangedError(ValueError):
    """The selected illustration no longer matches its locked bytes or size."""


def _asset_record(key: str) -> dict:
    manifest = json.loads(LOCK_FILE.read_text(encoding="utf-8"))
    return manifest["assets"][key]


def verify_locked_artwork(key: str, candidate: Path | None = None) -> Path:
    """Return the pinned image path, raising if its native bytes changed.

    ``candidate`` supports a copied image in a temporary test/project. It must
    have identical bytes and dimensions to the pinned image. No image is edited.
    """
    record = _asset_record(key)
    canonical = (REPOSITORY / record["path"]).resolve()
    if not canonical.is_relative_to(REPOSITORY):
        raise ArtworkChangedError(f"Locked artwork path escapes repository: {key}")
    path = Path(candidate) if candidate is not None else canonical
    if not path.is_file():
        raise FileNotFoundError(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != record["sha256"]:
        raise ArtworkChangedError(
            f"{key} changed: expected SHA-256 {record['sha256']}, got {digest}. "
            "Keep the locked image; save new generation attempts under new filenames."
        )
    with Image.open(path) as image:
        native = list(image.size)
    if native != record["native_px"]:
        raise ArtworkChangedError(
            f"{key} native dimensions changed: expected {record['native_px']}, got {native}"
        )
    return path


def verify_all_artwork() -> dict[str, str]:
    """Verify every registered image without changing any files."""
    keys = json.loads(LOCK_FILE.read_text(encoding="utf-8"))["assets"]
    return {key: str(verify_locked_artwork(key)) for key in keys}


if __name__ == "__main__":
    for name, location in verify_all_artwork().items():
        print(f"LOCK OK  {name}: {location}")
