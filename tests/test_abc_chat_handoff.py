"""ABC chat attachment transport regression: real bytes, not a visible thumbnail."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from PIL import Image

from engine.abc_chat_handoff import ChatSourceError, resolve_attachment_manifest
from engine.abc_start import run


def _png(path: Path, rgb):
    Image.new("RGB", (130, 210), rgb).save(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _manifest(tmp_path: Path, rows: list[dict]) -> Path:
    out = tmp_path / "attachments.json"
    out.write_text(json.dumps({"schema_version": 1, "attachments": rows}))
    return out


def test_single_genuine_image_manifest_runs_abc_start(tmp_path):
    photo = tmp_path / "Delphina.png"
    digest = _png(photo, (123, 30, 79))
    manifest = _manifest(tmp_path, [{"path": str(photo), "sha256": digest}])
    resolved = resolve_attachment_manifest(manifest)
    assert resolved == photo.resolve()
    result = run(None, tmp_path / "output", attachment_manifest=manifest)
    assert result["look_count"] == 1
    assert result["photo_count"] == 1
    assert result["status"] == "SOURCE_REVIEW_CREATED_NOT_FINAL"
    assert result["final_release"] == "BLOCKED / NOT APPROVED"
    assert hashlib.sha256(photo.read_bytes()).hexdigest() == digest


def test_grouped_chat_images_create_separate_looks(tmp_path):
    paths = [tmp_path/"front.png", tmp_path/"back.png", tmp_path/"other.png"]
    rows = []
    for i, file in enumerate(paths):
        digest = _png(file, (60 + i*30, 40, 30))
        rows.append({"path": str(file), "sha256": digest,
                     "look_group": "Delphina" if i < 2 else "Other"})
    manifest = _manifest(tmp_path, rows)
    output = tmp_path/"output"
    result = run(None, output, attachment_manifest=manifest)
    assert result["look_count"] == 2
    assert result["photo_count"] == 3
    assert len(list(output.glob("ABC-SRC-*_REVIEW_NOT_APPROVED.pdf"))) == 2


def test_fail_closed_on_missing_chat_file_or_bad_hash(tmp_path):
    real = tmp_path/"real.png"
    _png(real, (10,20,30))
    bad = _manifest(tmp_path, [{"path": str(real), "sha256": "0"*64}])
    with pytest.raises(ChatSourceError, match="SHA-256"):
        resolve_attachment_manifest(bad)
    missing = _manifest(tmp_path, [{"path": str(tmp_path/"in-chat-only.png")}])
    with pytest.raises(ChatSourceError, match="missing"):
        resolve_attachment_manifest(missing)


def test_refuse_unsupported_attachment_identifiers_and_bad_manifest(tmp_path):
    manifest=tmp_path/"attachments.json"
    manifest.write_text('["delphina-chat-preview"]')
    with pytest.raises(ChatSourceError):
        resolve_attachment_manifest(manifest)
    manifest.write_text(json.dumps({"schema_version": 1,
        "attachments": [{"path": "https://media.canva.com/preview.png"}]}))
    with pytest.raises(ChatSourceError, match="missing"):
        resolve_attachment_manifest(manifest)
    assert not (tmp_path/"output").exists()


def test_no_implicit_substitution_of_fixed_abc_reference(tmp_path):
    empty = tmp_path/"empty"
    empty.mkdir()
    # A fixed style reference in repository must never be treated as new
    # garment source when the user has supplied no actual chat file.
    with pytest.raises(Exception):
        run(None, tmp_path/"out", input_dir=empty)
