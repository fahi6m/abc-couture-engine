"""Acceptance checks for the experimental AP-01 v003 artifact."""

import hashlib
import json
from pathlib import Path

import fitz


ROOT = Path(__file__).parents[1]
V3 = ROOT / "projects/experimental/agent-provocateur-ABC-AP-01/v003"
PDF = V3 / "output/ABC_AP_01_Coeur_de_Creme_EXPERIMENT_v003.pdf"


def test_v003_pdf_and_audit_are_consistent():
    assert PDF.is_file()
    doc = fitz.open(PDF)
    assert len(doc) == 8
    assert all(page.rect.width > page.rect.height for page in doc)
    audit = json.loads((V3 / "output/HIGH_DEFINITION_AUDIT_v003.json").read_text())
    assert audit["new_generated_four_view"] is True
    assert audit["pdf_sha256"] == hashlib.sha256(PDF.read_bytes()).hexdigest()
    assert audit["text_spans_outside_page"] == 0


def test_v003_preserves_five_source_images_and_consistent_codes():
    originals = sorted((V3 / "reference_original").glob("photo_*.png"))
    assert len(originals) == 5
    register = (V3 / "output/MATERIAL_CODE_CONSISTENCY_v003.md").read_text()
    for code in ("F01", "F02", "T01", "T02", "H01", "S01"):
        assert code in register
    pdf_text = "\n".join(page.get_text() for page in fitz.open(PDF))
    assert "BACK ZIP / SOURCE TEXT" not in pdf_text

