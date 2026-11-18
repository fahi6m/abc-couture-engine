"""Acceptance tests for the independent v005 couture release gate."""
import hashlib
import json
from pathlib import Path

from engine.ap01_independent_visual_audit import audit_existing


ROOT = Path(__file__).parents[1]
OUT = ROOT / "review_outputs"


def test_release_is_blocked_if_fidelity_not_verified():
    result = audit_existing(OUT)
    assert result["page_count"] == 15
    assert result["release"] == "NOT APPROVED"
    assert result["status"] == "BLOCKED"
    assert result["fidelity_verified"] is False
    assert result["true_orthographic_side_illustration_verified"] is False
    assert result["production_ready"] is False
    assert not result["errors"]


def test_independent_report_detects_angle_and_protocol_gaps():
    result = json.loads(
        (OUT / "independent_qa/AP01_v005_INDEPENDENT_QUALITY_DECISION.json").read_text()
    )
    codes = {w["code"] for w in result["warnings"]}
    assert "MISLEADING_ORTHOGRAPHIC_SIDE_LABEL" in codes
    assert "TRUE_SIDE_EVIDENCE_OVERSTATED" in codes
    assert "ITALIAN_ABC_PROTOCOL_INCOMPLETE" in codes
    assert "INSUFFICIENT_SOURCE_PIXEL_DENSITY" in codes
    assert sum(result["protocol_section_counts"].values()) == 18
    contact = OUT / "independent_qa/AP01_v005_15_PAGE_CONTACT_SHEET.png"
    assert contact.is_file() and contact.stat().st_size > 100_000


def test_pdf_is_not_mutated_by_independent_audit():
    report = json.loads((OUT / "ABC_AP01_v005_QC.json").read_text())
    path = OUT / "ABC_AP01_v005_EVIDENCE_REVIEW_NOT_APPROVED.pdf"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == report["v005_sha256"]
