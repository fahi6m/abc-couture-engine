"""Regression test for v008 cover, index and source-image preservation."""
import hashlib
import json
import zipfile
from pathlib import Path

import fitz

from engine.ap01_v008_cover_consistency import PDF_NAME, TITLE_INDEX
from engine.ap01_v007_page_number_repair import image_digests

ROOT=Path(__file__).parents[1]
OUT=ROOT/"v008_outputs"
PRIOR=ROOT/"v007_outputs/ABC_AP01_v007_PAGE_NUMBERED_REVIEW_NOT_APPROVED.pdf"


def test_cover_matches_16_page_document_and_originals():
    pdf=OUT/PDF_NAME
    report=json.loads((OUT/"ABC_AP01_v008_QC_REPORT.json").read_text())
    assert pdf.is_file()
    assert report["pages"]==16
    assert report["cover_page_count_matches_pdf"]
    assert report["index_pages_11_to_16_linked"]
    assert report["embedded_source_images_sha256_unchanged"]
    assert report["side_angle_photo_correctly_labeled"]
    assert not report["four_view_couture_illustration_verified"]
    assert not report["factory_pattern_ready"]
    assert report["final_release"].startswith("BLOCKED")
    assert report["pdf_sha256"]==hashlib.sha256(pdf.read_bytes()).hexdigest()
    with fitz.open(PRIOR) as old,fitz.open(pdf) as new:
        assert len(new)==16
        assert image_digests(new)==image_digests(old)
        cover=new[0].get_text()
        assert "SOURCE REVIEW v008 / NOT APPROVED" in cover
        assert "1 look / 16 A3 landscape pages" in cover
        assert "EXPERIMENTAL REBUILD v004" not in cover
        assert "1 look / 10 landscape pages" not in cover
        for number, title in TITLE_INDEX.items():
            assert f"{number}. {title}" in cover
            assert any(link.get("page")==number-1 for link in new[0].get_links())
        for number,page in enumerate(new,1):
            assert page.search_for(f"{number} / 16")
        assert new[10].search_for("SIDE ANGLE / WORN")
        assert not new[10].search_for("TRUE SIDE / WORN")


def test_zip_contains_verified_pdf_and_bengali_instructions():
    path=OUT/"ABC_AP01_v008_Review_Package.zip"
    assert path.is_file()
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        assert PDF_NAME in z.namelist()
        assert "README_BN.txt" in z.namelist()
        assert "NOT APPROVED" in z.read("README_BN.txt").decode("utf8") or "Final" in z.read("README_BN.txt").decode("utf8")
        assert hashlib.sha256(z.read(PDF_NAME)).hexdigest()==hashlib.sha256((OUT/PDF_NAME).read_bytes()).hexdigest()
