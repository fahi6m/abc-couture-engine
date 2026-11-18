"""End-to-end v006 source-semantic and immutable artwork acceptance checks."""
import hashlib
import json
from pathlib import Path

import fitz

from engine.ap01_v006_semantic_review import PDF_NAME

ROOT=Path(__file__).parents[1]
OUT=ROOT/"v006_outputs"
PREV=ROOT/"review_outputs"/"ABC_AP01_v005_EVIDENCE_REVIEW_NOT_APPROVED.pdf"


def test_v006_corrects_side_angle_and_blocks_release():
    pdf=OUT/PDF_NAME
    report=json.loads((OUT/"ABC_AP01_v006_SEMANTIC_QC.json").read_text())
    assert pdf.exists()
    assert report["page_count"]==16
    assert report["status"]=="BLOCKED / NOT APPROVED"
    assert report["visual_fidelity_verified"] is False
    assert report["original_side_photo_is_orthographic"] is False
    assert report["industrial_pattern_ready"] is False
    assert report["corrected_true_side_label"] is True
    assert report["illustration_gate"]["status"]=="BLOCKED"
    assert report["source_views"]["true_side"]["projection"]=="side_angle_photo"
    assert report["source_views"]["true_side"]["kind"]=="source_photo"
    assert report["protocol_status_counts"]=={"PASS":6,"PARTIAL":9,"BLOCKED":3}
    assert report["pdf_sha256"]==hashlib.sha256(pdf.read_bytes()).hexdigest()
    assert report["source_v005_sha256"]==hashlib.sha256(PREV.read_bytes()).hexdigest()
    with fitz.open(pdf) as doc:
        assert len(doc)==16
        assert all(abs(page.rect.width-1190.55)<3 and abs(page.rect.height-841.89)<3 for page in doc)
        assert not doc[10].search_for("TRUE SIDE / WORN")
        assert doc[10].search_for("SIDE ANGLE / WORN")
        assert "TRUE ORTHOGRAPHIC SIDE: MISSING" in doc[15].get_text()
        assert "NOT APPROVED" in doc[15].get_text()


def test_first_ten_source_pages_pixel_identical():
    with fitz.open(PREV) as previous, fitz.open(OUT/PDF_NAME) as new:
        for index in range(10):
            a=previous[index].get_pixmap(matrix=fitz.Matrix(.3,.3),alpha=False)
            b=new[index].get_pixmap(matrix=fitz.Matrix(.3,.3),alpha=False)
            assert (a.width,a.height)==(b.width,b.height)
            assert hashlib.sha256(a.samples).digest()==hashlib.sha256(b.samples).digest()


def test_reviewer_contact_sheet_and_previews_are_real():
    for name in ("ABC_AP01_v006_16_PAGE_CONTACT_SHEET.png",
                 "ABC_AP01_v006_page_11.png",
                 "ABC_AP01_v006_page_16.png"):
        file=OUT/name
        assert file.exists() and file.stat().st_size>20_000
