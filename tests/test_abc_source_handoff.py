"""Integration test using the actual fixed five-page ABC source reference.

This test verifies a real generated A3 review PDF, not a user-approved
four-view couture illustration or manufacturing-ready pattern.
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import fitz

from engine.abc_source_handoff import run

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"references/fixed/ABC_ARCHIVE_INPUT_5PAGE_REFERENCE.pdf"
EXPECTED_SOURCE_SHA="973339ab430f23646b6554dff4a4f8f37076f74221eb6c7813df8f9b97a321a7"


def test_real_reference_input_to_a3_review_and_archive(tmp_path):
    assert SOURCE.is_file()
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==EXPECTED_SOURCE_SHA
    report=run(SOURCE,tmp_path/"review",root=ROOT)
    assert report["looks"]==5
    assert report["original_pdf_embedded_photos"]>=20
    assert report["pdf_pages"]==21
    assert report["final_release"]=="BLOCKED / NOT APPROVED"
    output=tmp_path/"review"
    manifest=json.loads((output/"evidence/SOURCE_EVIDENCE_MANIFEST.json").read_text())
    assert manifest["product_count"]==5
    assert all(x["original_images"] for x in manifest["products"])
    for look in manifest["products"]:
        assert look["release"]=="NOT APPROVED"
        for image in look["original_images"]:
            path=output/"evidence"/image["relative_path"]
            assert path.is_file()
            assert hashlib.sha256(path.read_bytes()).hexdigest()==image["sha256"]
    pdf=output/"ABC_Source_Review_NOT_APPROVED.pdf"
    with fitz.open(pdf) as doc:
        assert len(doc)==21
        assert all(abs(x.rect.width-1190.55)<3 and abs(x.rect.height-841.89)<3 for x in doc)
        assert all(x.get_text().strip() for x in doc)
        assert "REVIEW ONLY" in doc[0].get_text()
        assert "NOT GENERATED" in doc[1].get_text()
    archive=output/"ABC_Source_Review_NOT_APPROVED.zip"
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert "ABC_Source_Review_NOT_APPROVED.pdf" in z.namelist()
        assert any(s.lower().endswith((".jpg", ".jpeg", ".png", ".webp")) for s in z.namelist())


def test_never_overwrite_an_existing_run(tmp_path):
    output=tmp_path/"existing"
    output.mkdir()
    (output/"keep.txt").write_text("untouched")
    import pytest
    with pytest.raises(FileExistsError):
        run(SOURCE,output,root=ROOT)
    assert (output/"keep.txt").read_text()=="untouched"
