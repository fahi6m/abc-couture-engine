"""End-to-end regression using a genuine, user-supplied product PDF when present.

This verifies the source checkpoint. It cannot certify couture art or release.
"""
from __future__ import annotations

import hashlib
import json
import os
import zipfile
from pathlib import Path

import fitz
import pytest

from engine.abc_start import run

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "projects/AP_2026_Vitoria_Balconette_Bra/source_pdf/1-AP-Lingerie-2026-Online-71-140-.pdf"
EXPECTED_SHA = "0765b49166ce2787b808a6209ab9fd96584133531de00fc6fea4e73aead5cb0f"


@pytest.fixture
def real_source():
    path = Path(os.environ.get("ABC_REAL_PRODUCT_PDF", DEFAULT_SOURCE))
    if not path.is_file():
        pytest.skip("User-supplied Vitoria PDF is not present in this workspace")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == EXPECTED_SHA
    return path


def test_real_product_pdf_identity_media_alpha_and_dossier_gate(real_source, tmp_path):
    result = run(real_source, tmp_path / "vitoria-review")
    assert result["status"] == "SOURCE_REVIEW_CREATED_NOT_FINAL"
    assert (result["look_count"], result["photo_count"]) == (1, 5)
    assert result["final_release"] == "BLOCKED / NOT APPROVED"
    evidence = tmp_path / "vitoria-review/evidence"
    manifest = json.loads((evidence / "SOURCE_EVIDENCE_MANIFEST.json").read_text())
    product = manifest["products"][0]
    identity = product["product_identity"]
    assert identity["name"] == "Vitoria Balconette Underwired Bra"
    assert identity["sku"] == "AP12928603690"
    assert identity["price"] == "510" and identity["currency"] == "AED"
    assert identity["variant"] is None
    images = product["original_images"]
    assert len(images) == 5
    assert sum(bool(x.get("soft_mask_relative_path")) for x in images) == 2
    for image in images:
        assert (image["width_px"], image["height_px"]) == (576, 720)
        for hash_field, path_field in (("sha256", "relative_path"),
                                       ("soft_mask_sha256", "soft_mask_relative_path"),
                                       ("display_sha256", "display_relative_path")):
            if path_field in image:
                path = evidence / image[path_field]
                assert hashlib.sha256(path.read_bytes()).hexdigest() == image[hash_field]
    with fitz.open(result["combined_pdf"]) as pdf:
        assert len(pdf) == 5
        assert "Vitoria Balconette Underwired Bra" in pdf[1].get_text()
    with zipfile.ZipFile(result["zip"]) as archive:
        assert archive.testzip() is None
        assert any(name.endswith("_display_rgba.png") for name in archive.namelist())


def test_one_command_uses_current_attachment_manifest_environment(real_source, tmp_path, monkeypatch):
    manifest = tmp_path / "current-message.json"
    manifest.write_text(json.dumps({"schema_version": 1, "attachments": [{
        "path": str(real_source), "sha256": EXPECTED_SHA,
    }]}))
    monkeypatch.delenv("ABC_INPUT_PATH", raising=False)
    monkeypatch.setenv("ABC_CURRENT_ATTACHMENT_MANIFEST", str(manifest))
    result = run(None, tmp_path / "from-current-message")
    assert result["input"] == str(real_source.resolve())
    assert result["look_count"] == 1
    assert result["photo_count"] == 5
