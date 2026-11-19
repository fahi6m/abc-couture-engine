"""Materialize actual user chat attachments into the existing ABC START input route.

The agent or connector first needs access to real attachment bytes and their
local file paths. Visual understanding of an inline chat image alone is not
an authenticated copy of its pixels; this module never fakes such access.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path

ALLOWED = {".pdf", ".pptx", ".png", ".jpg", ".jpeg", ".webp"}
PHOTOS = ALLOWED - {".pdf", ".pptx"}


class ChatSourceError(ValueError):
    pass


def _safe(text: str) -> str:
    name = re.sub(r"[^A-Za-z0-9_-]+", "_", str(text)).strip("_")
    return name[:75] or "source"


def _hash(path: Path) -> str:
    d = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            d.update(chunk)
    return d.hexdigest()


def resolve_attachment_manifest(manifest_file: Path) -> Path:
    """Return one original file or a staged, hash-preserving set of photographs.

    Format:
      {"schema_version":1,"attachments":[
        {"path":"/absolute/accessible/file.jpg","sha256":"optional","look_group":"optional"}
      ]}
    The manifest must describe THIS requested source, not historical references.
    All source files remain unchanged. Hashes are checked both before and after
    staging. No remote URLs, thumbnails, or bare chat-image identifiers qualify.
    """
    manifest_file = Path(manifest_file).expanduser().resolve()
    if not manifest_file.is_file():
        raise ChatSourceError("Chat attachment manifest not found in this workspace")
    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ChatSourceError("Unreadable chat attachment manifest") from exc
    rows = manifest.get("attachments") if isinstance(manifest, dict) else None
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1 or not isinstance(rows, list) or not rows:
        raise ChatSourceError("Manifest must declare at least one real attachment")
    if len(rows) > 100:
        raise ChatSourceError("Too many chat attachments; use a grouped source archive")
    resolved = []
    for i, record in enumerate(rows, 1):
        if not isinstance(record, dict) or not isinstance(record.get("path"), str):
            raise ChatSourceError(f"Attachment {i} has no accessible file path")
        path = Path(record["path"]).expanduser().resolve()
        if not path.is_file() or path.suffix.lower() not in ALLOWED:
            raise ChatSourceError(f"Attachment {i} is missing or not a supported source file")
        if path.stat().st_size == 0:
            raise ChatSourceError(f"Attachment {i} is empty")
        original_hash = _hash(path)
        if record.get("sha256") is not None and original_hash != record["sha256"]:
            raise ChatSourceError(f"Attachment {i} original SHA-256 mismatch")
        look_group = record.get("look_group")
        if look_group is not None and (not isinstance(look_group, str) or not look_group.strip()):
            raise ChatSourceError(f"Attachment {i} has an invalid look_group")
        resolved.append((path, original_hash, look_group))
    if len(resolved) == 1:
        if resolved[0][2] is not None:
            raise ChatSourceError("Single attachment does not require look_group")
        return resolved[0][0]

    if any(path.suffix.lower() not in PHOTOS for path, _, _ in resolved):
        raise ChatSourceError("Multiple attachments must be photographs; bundle multi-PDF/PPTX work explicitly")

    # The existing ABC input route interprets flat image folders as one look and
    # optional subfolders as multiple independent garment looks.
    groups = {group for _, _, group in resolved}
    if None in groups and len(groups) > 1:
        raise ChatSourceError("Some images have look_group while others do not")
    target = Path(tempfile.mkdtemp(prefix="abc-chat-photos-"))
    for i, (source, expected_hash, group) in enumerate(resolved, 1):
        folder = target / _safe(group) if group else target
        folder.mkdir(parents=True, exist_ok=True)
        destination = folder / (f"{i:03d}_{expected_hash[:12]}" + source.suffix.lower())
        shutil.copyfile(source, destination)
        if _hash(destination) != expected_hash:
            raise ChatSourceError("Staged chat image checksum mismatch")
    return target
