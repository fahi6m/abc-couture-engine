"""Acceptance checks for the experimental AP-01 v004 artifact."""

import hashlib
import json
from pathlib import Path

import fitz


ROOT = Path(__file__).parents[1]
V4 = ROOT / "projects/experimental/agent-provocateur-ABC-AP-01/v004"
PDF = V4 / "output/ABC_AP_01_Coeur_de_Creme_EXPERIMENT_v004.pdf"


def test_v004_pdf_integrity_and_generation_status():
    assert PDF.is_file()
    doc = fitz.open(PDF)
    assert len(doc) == 10
    assert all(page.rect.width > page.rect.height for page in doc)
    audit = json.loads((V4 / "output/HIGH_DEFINITION_AUDIT_v004.json").read_text())
    assert audit["new_generated_four_view"] is False
    assert audit["art_reused_from_v003"] is True
    assert audit["pdf_sha256"] == hashlib.sha256(PDF.read_bytes()).hexdigest()
    assert audit["text_spans_outside_page"] == 0


def test_v004_source_manifest_and_component_register():
    manifest = json.loads((V4 / "output/SOURCE_EVIDENCE_MANIFEST_v004.json").read_text())
    assert len(manifest["source_photographs"]) == 5
    register = (V4 / "output/MATERIAL_CODE_CONSISTENCY_v004.md").read_text()
    for code in ("F01", "F02", "T01", "T02", "H01", "S01"):
        assert code in register
    pdf_text = "\n".join(page.get_text() for page in fitz.open(PDF))
    assert "BACK ZIP / SOURCE TEXT" not in pdf_text

