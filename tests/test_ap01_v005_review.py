"""Acceptance checks for independent v005 AP-01 evidence-review output."""
import hashlib
import json
from pathlib import Path

import fitz

from engine.ap01_v005_review import OUTPUT, V4, digest

ROOT = Path(__file__).parents[1]
OUT = ROOT / "review_outputs"
PDF = OUT / "ABC_AP01_v005_EVIDENCE_REVIEW_NOT_APPROVED.pdf"
QC = OUT / "ABC_AP01_v005_QC.json"


def test_v005_review_structure_and_provenance():
    assert PDF.is_file()
    assert QC.is_file()
    report = json.loads(QC.read_text())
    assert report["status"] == "PARTIAL"
    assert report["protocol_completeness"] == "STRUCTURAL_PASS"
    assert report["release_decision"] == "NOT APPROVED / USER REVIEW REQUIRED"
    assert report["source_checksums_verified"] == 5
    assert report["four_view_illustration_verified"] is False
    assert report["pattern_cutting_ready"] is False
    assert len(report["protocol_18_sections"]) == 18
    assert report["v005_sha256"] == digest(PDF)
    assert report["source_v004_sha256"] == digest(OUTPUT)
    with fitz.open(PDF) as pdf:
        assert len(pdf) == 15
        assert all(p.rect.width > p.rect.height for p in pdf)
        assert all(abs(p.rect.width-1190.55)<3 and abs(p.rect.height-841.89)<3 for p in pdf)
        assert "NOT APPROVED" in pdf[14].get_text()


def test_v005_does_not_visually_change_existing_ten_pages():
    with fitz.open(OUTPUT) as previous, fitz.open(PDF) as review:
        assert len(previous) == 10
        for n in range(10):
            # Rasterize at deliberately reduced scale for deterministic equivalence.
            a = previous[n].get_pixmap(matrix=fitz.Matrix(0.3,0.3),alpha=False)
            b = review[n].get_pixmap(matrix=fitz.Matrix(0.3,0.3),alpha=False)
            assert (a.width,a.height) == (b.width,b.height)
            assert hashlib.sha256(a.samples).digest()==hashlib.sha256(b.samples).digest()


def test_v005_original_reference_view_manifest():
    manifest=json.loads((OUT/"ABC_AP01_v005_View_Manifest.json").read_text())
    views=manifest["ABC-AP-01"]
    assert set(views)=={"front","true_side","three_quarter","back"}
    for item in views.values():
        p=Path(item["source"])
        assert p.is_file()
        assert digest(p)==item["sha256"]
        assert item["representation"]=="ORIGINAL PHOTO / NOT AN ILLUSTRATION"
