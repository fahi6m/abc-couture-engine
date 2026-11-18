"""Checks for the isolated source-driven drawing repair artifact."""

import hashlib
import json
from pathlib import Path

import fitz


ROOT = Path(__file__).parents[1]
ART = ROOT / "projects/experimental/agent-provocateur-ABC-AP-01/drawing_pipeline_repair_v001"
PDF = ART / "output/ABC_AP_01_DRAWING_PIPELINE_REPAIR_v001.pdf"


def test_repaired_pipeline_pdf_and_vector_assets():
    doc = fitz.open(PDF)
    assert len(doc) == 5
    assert all(page.rect.width > page.rect.height for page in doc)
    audit = json.loads((ART / "output/DRAWING_PIPELINE_REPAIR_AUDIT_v001.json").read_text())
    assert audit["source_driven_repair"].startswith("PASS")
    assert audit["text_spans_outside_page"] == 0
    assert audit["pdf_sha256"] == hashlib.sha256(PDF.read_bytes()).hexdigest()
    assert (ART / "vector/front_flat.svg").is_file()
    assert (ART / "vector/back_flat.svg").is_file()


def test_repaired_pdf_has_evidence_labels_and_component_ids():
    text = "\n".join(page.get_text() for page in fitz.open(PDF))
    for token in ("F01", "F02", "T01", "T02", "H01", "S01", "PROPOSED / TBC", "LAB MUST CONFIRM"):
        assert token in text

