"""Regression: ABC START writes executable look-specific production work orders.

These tests do not claim that image artwork was produced. They enforce a
truthful boundary between verified source input and actual couture production.
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import pytest

from engine.abc_start import run
from engine.abc_production_handoff import (
    ProductionHandoffError, prepare_production_jobs, REQUIRED_VIEWS,
)
from engine.abc_structural_reference import PAGE_ROLES, SHA256

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "references/fixed/ABC_ARCHIVE_INPUT_5PAGE_REFERENCE.pdf"


def test_real_reference_generates_five_distinct_production_jobs(tmp_path):
    out = tmp_path / "abc"
    response = run(SAMPLE, out)
    assert response["status"] == "SOURCE_REVIEW_CREATED_NOT_FINAL"
    assert response["look_count"] == 5
    assert response["production_job_count"] == 5
    assert len(response["production_jobs"]) == 5
    source_hashes = set()
    for i, location in enumerate(response["production_jobs"], 1):
        path = Path(location)
        assert path.is_file() and path.parent.name == "production_jobs"
        job = json.loads(path.read_text(encoding="utf-8"))
        assert job["look_id"] == f"ABC-SRC-{i:03d}"
        assert job["owner_approval"] is False
        assert job["factory_pattern_ready"] is False
        assert job["release_status"].startswith("PRODUCTION_BLOCKED")
        assert job["structural_authority"]["sha256"] == SHA256
        assert job["structural_authority"]["roles_in_order"] == list(PAGE_ROLES)
        assert job["protocol_authority"]["sections"]
        assert [s["id"] for s in job["protocol_authority"]["sections"]] == list(range(1, 19))
        assert all(s["status"] == "NOT_REVIEWED" for s in job["protocol_authority"]["sections"])
        assert [x["reference_page_role"] for x in job["production_stages"]] == list(PAGE_ROLES)
        assert all(x["status"] == "NOT_GENERATED" for x in job["production_stages"][:5])
        assert job["production_stages"][-1]["status"] == "SOURCE_BYTES_VERIFIED"
        assert job["production_stages"][0]["required_views"] == list(REQUIRED_VIEWS)
        assert job["source_photo_count"] > 0
        for photo in job["source_photographs"]:
            path = out / "evidence" / photo["relative_to_evidence"]
            assert path.is_file()
            assert hashlib.sha256(path.read_bytes()).hexdigest() == photo["sha256"]
            source_hashes.add(photo["sha256"])
    assert len(source_hashes) >= 20
    with zipfile.ZipFile(response["zip"]) as archive:
        assert archive.testzip() is None
        assert len([x for x in archive.namelist() if x.endswith("_PRODUCTION_JOB.json")]) == 5
        assert len([x for x in archive.namelist() if x.endswith("_REVIEW_NOT_APPROVED.pdf")]) == 5
        assert "ABC_Source_Review_NOT_APPROVED.pdf" in archive.namelist()


def test_missing_reference_photo_fails_without_relabeling_as_complete(tmp_path):
    out = tmp_path / "abc"
    result = run(SAMPLE, out)
    first = json.loads(Path(result["production_jobs"][0]).read_text())
    source_path = out / "evidence" / first["source_photographs"][0]["relative_to_evidence"]
    source_path.unlink()
    manifest = json.loads((out / "evidence/SOURCE_EVIDENCE_MANIFEST.json").read_text())
    with pytest.raises(ProductionHandoffError, match="missing"):
        prepare_production_jobs(manifest, out / "evidence", tmp_path / "new")
    assert not (tmp_path / "new" / "production_jobs").exists()


def test_structural_reference_is_not_used_as_garment_source(tmp_path):
    response = run(SAMPLE, tmp_path / "out")
    job = json.loads(Path(response["production_jobs"][0]).read_text())
    assert job["structural_authority"]["path"].startswith("references/approved/")
    assert job["source_authority"] == "CURRENT_GARMENT_REFERENCE_ONLY"
    assert job["style_authority"]["role"].endswith("NEVER_GARMENT_EVIDENCE")
    assert not job["owner_approval"]
