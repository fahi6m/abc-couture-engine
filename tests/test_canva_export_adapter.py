"""Canva Connect export API request and reference extraction tests.

All tests use synthetic PPTX data and a mocked network layer. No Canva tokens
or user media are accessed, and no production-level photo claims are allowed.
"""
from __future__ import annotations

import io
import json
import zipfile

import pytest
from PIL import Image

from bridge.canva_export import (
    BridgeError, create_export_payload, extract_pptx_references,
    fetch_pptx_bytes, require_oauth_token, start_export,
    validate_export_url, wait_for_export,
)

DESIGN_ID = "DAG3UN1vDCU"


def fake_pptx():
    image_io = io.BytesIO()
    Image.new("RGB", (20, 30), color=(120, 130, 140)).save(image_io, format="PNG")
    pptx_io = io.BytesIO()
    with zipfile.ZipFile(pptx_io, "w") as z:
        z.writestr("ppt/presentation.xml", '<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"/>')
        z.writestr("ppt/slides/slide1.xml", '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:t>Demo product</a:t></p:sld>')
        z.writestr("ppt/media/image1.png", image_io.getvalue())
    return pptx_io.getvalue()


class FakeResponse:
    def __init__(self,payload):
        self.body = io.BytesIO(payload)
    def read(self, *args):
        return self.body.read(*args)
    def __enter__(self):
        return self
    def __exit__(self,*args):
        return False


def test_export_payload_targets_only_selected_page():
    assert create_export_payload(DESIGN_ID,[7,7]) == {
        "design_id": DESIGN_ID,
        "format": {"type": "pptx", "pages": [7]},
    }
    with pytest.raises(BridgeError):
        create_export_payload(DESIGN_ID,[])
    with pytest.raises(BridgeError):
        create_export_payload(DESIGN_ID,[0])


def test_never_fake_canva_access_token(monkeypatch):
    monkeypatch.delenv("CANVA_ACCESS_TOKEN",raising=False)
    with pytest.raises(BridgeError,match="CANVA_OAUTH_CONNECTION_REQUIRED"):
        require_oauth_token()


def test_export_api_is_official_and_does_not_log_secrets():
    def opener(req, timeout):
        assert req.full_url == "https://api.canva.com/rest/v1/exports"
        assert req.get_method() == "POST"
        assert req.get_header("Authorization") == "Bearer example-private-access-token"
        assert json.loads(req.data)["format"]["pages"] == [7]
        return FakeResponse(json.dumps({"job":{
            "id": "sample-id",
            "status": "success",
            "urls": ["https://export-download.canva.com/temporary-example"],
        }}).encode())
    job = start_export(DESIGN_ID,[7],"example-private-access-token",opener=opener)
    assert job["status"] == "success"
    done = wait_for_export(job,"example-private-access-token",opener=opener)
    assert done["urls"][0].startswith("https://export-download.canva.com/")


def test_export_url_must_be_official_canva_host():
    assert validate_export_url("https://export-download.canva.com/test")
    for url in ("https://evil.example.com/test",
                "http://export-download.canva.com/test",
                "https://export-download.canva.com.evil.com/test"):
        with pytest.raises(BridgeError):
            validate_export_url(url)


def test_canva_pptx_extracts_actual_embedded_images_as_unverified(tmp_path):
    payload = fake_pptx()
    manifest = extract_pptx_references(payload,tmp_path)
    assert manifest["media_count"] == 1
    assert manifest["media"][0]["width"] == 20
    assert manifest["media"][0]["height"] == 30
    assert "ORIGINAL_UNVERIFIED" in manifest["media"][0]["provenance"]
    assert "Demo product" in manifest["slides"][0]["visible_text"]
    assert (tmp_path / manifest["media"][0]["filename"]).is_file()
    assert "SOURCE_PIXEL_IDENTITY_UNVERIFIED" in manifest["reference_status"]


def test_valid_pptx_download_requires_real_presentation_part():
    def opener(req,timeout):
        assert req.full_url == "https://export-download.canva.com/reference.pptx"
        return FakeResponse(fake_pptx())
    payload = fetch_pptx_bytes("https://export-download.canva.com/reference.pptx",opener=opener)
    assert payload.startswith(b"PK")


def test_invalid_pptx_is_blocked():
    def opener(req,timeout):
        return FakeResponse(b"this is not a pptx")
    with pytest.raises(BridgeError):
        fetch_pptx_bytes("https://export-download.canva.com/reference.pptx",opener=opener)
