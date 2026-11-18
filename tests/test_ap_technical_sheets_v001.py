"""Acceptance checks for the isolated technical-sheet review artifact."""

import hashlib
import json
from pathlib import Path

import fitz


ROOT = Path(__file__).parents[1]
ART = ROOT / "projects/experimental/agent-provocateur-ABC-AP-01/technical_sheets_v001"
PDF = ART / "output/ABC_AP_01_TECHNICAL_SHEETS_REVIEW_v001.pdf"


def test_technical_review_pdf_is_four_landscape_pages():
    doc = fitz.open(PDF)
    assert len(doc) == 4
    assert all(page.rect.width > page.rect.height for page in doc)
    audit = json.loads((ART / "output/TECHNICAL_SHEETS_AUDIT_v001.json").read_text())
    assert audit["pdf_sha256"] == hashlib.sha256(PDF.read_bytes()).hexdigest()
    assert audit["benchmark_asset_available"] is False
    assert audit["text_spans_outside_page"] == 0


def test_technical_review_has_stable_component_ids_and_tbc_language():
    text = "\n".join(page.get_text() for page in fitz.open(PDF))
    for code in ("F01", "F02", "T01", "T02", "H01", "S01"):
        assert code in text
    assert "PROPOSED / TBC" in text
    assert "LAB MUST CONFIRM" in text

