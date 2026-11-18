"""Reference and illustration asset ingestion with integrity metadata."""

import hashlib
from pathlib import Path

from PIL import Image

from .models import Asset


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_image(path: str | Path, *, kind: str = "reference", view: str | None = None) -> Asset:
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    with Image.open(source) as image:
        width, height = image.size
        image.verify()
    return Asset(
        asset_id=source.stem,
        kind=kind,
        path=str(source),
        view=view,
        sha256=sha256_file(source),
        width=width,
        height=height,
    )
