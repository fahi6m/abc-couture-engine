"""Regression gate: new Codex chat can resume, but full couture production is blocked."""
from pathlib import Path
from bridge.readiness import build_report

def test_readiness_covers_new_chat_and_real_queue():
    report=build_report(Path("."))
    assert report["report_type"]=="ABC_COUTURE_ENGINE_READINESS"
    assert report["selection_engine_ready"] is True
    assert report["full_automatic_canva_to_dossier_ready"] is False
    checks=report["checks"]
    assert checks["original_italian_protocol"]["status"]=="PASS"
    assert checks["original_italian_protocol"]["section_count"]==18
    assert checks["new_chat_bootstrap"]["status"]=="PASS"
    assert checks["archive_catalogue"]["status"]=="PASS"
    assert checks["natural_language_resolution"]["status"]=="PASS"
    assert checks["persistent_selection_queue"]["status"]=="PASS"
    assert checks["original_reference_images"]["status"]=="BLOCKED"
    assert checks["canva_live_media_export"]["status"] in ("BLOCKED","WARNING")
    assert checks["full_18_section_couture_dossier"]["status"]=="BLOCKED"
    assert report["do_not_self_approve"] is True

def test_queue_entries_do_not_forge_original_evidence():
    report=build_report(Path("."))
    queue=report["checks"]["persistent_selection_queue"]
    ids={record["id"] for record in queue["selections"]}
    assert "CANVA-DAG3UN1vDCU-P0007" in ids
    assert "CANVA-DAG3sTYCwx4-P0005" in ids
    for item in queue["selections"]:
        assert item["status"] in ("metadata_pending","needs_original_media")

def test_readiness_missing_protocol_must_fail_closed(tmp_path):
    report=build_report(tmp_path)
    assert report["selection_engine_ready"] is False
    assert report["full_automatic_canva_to_dossier_ready"] is False
    assert report["checks"]["original_italian_protocol"]["status"]=="BLOCKED"
    assert report["checks"]["new_chat_bootstrap"]["status"]=="BLOCKED"
