"""Checks complete page numbering and original pixel evidence in v007."""
import hashlib
import json
from pathlib import Path

import fitz

from engine.ap01_v007_page_number_repair import PDF_NAME, image_digests

ROOT=Path(__file__).parents[1]
PREV=ROOT/"v006_outputs"/"ABC_AP01_v006_CORRECTED_VIEW_SEMANTICS_NOT_APPROVED.pdf"
OUT=ROOT/"v007_outputs"


def test_page_numbering_source_images_and_release():
    report=json.loads((OUT/"ABC_AP01_v007_QC_REPORT.json").read_text())
    target=OUT/PDF_NAME
    assert target.is_file()
    assert report["total_pages"]==16
    assert report["page_counters_updated"]==15
    assert report["page_numbering_consistent"] is True
    assert report["embedded_images_preserved_sha256"] is True
    assert report["true_orthographic_illustration_verified"] is False
    assert report["production_ready"] is False
    assert report["status"]=="PARTIAL / NOT APPROVED"
    assert report["output_sha256"]==hashlib.sha256(target.read_bytes()).hexdigest()
    with fitz.open(PREV) as old,fitz.open(target) as new:
        assert len(new)==len(old)==16
        assert image_digests(old)==image_digests(new)
        for i,page in enumerate(new,1):
            assert len(page.search_for(f"{i} / 16"))==1
            if i<=10:
                assert not page.search_for(f"{i} / 10")
            if 11<=i<=15:
                assert not page.search_for(f"{i} / 15")
        assert not new[10].search_for("TRUE SIDE / WORN")
        assert new[10].search_for("SIDE ANGLE / WORN")
        assert "TRUE ORTHOGRAPHIC SIDE: MISSING" in new[15].get_text()


def test_page_previews_and_contact_sheet():
    for filename in ("ABC_AP01_v007_ALL_16_PAGES.png",
                     "ABC_AP01_v007_page_01.png",
                     "ABC_AP01_v007_page_11.png",
                     "ABC_AP01_v007_page_16.png"):
        path=OUT/filename
        assert path.is_file() and path.stat().st_size>10_000
