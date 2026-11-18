"""Canva catalogue and selection queue regression tests.

No external service calls, no changes to user data and no factory-ready claims.
"""
import hashlib
import json

import pytest
from PIL import Image

from bridge.queue import (
    BridgeError, add_selection, capture_slide, create_codex_job,
    new_queue, new_registry, register_archive, selection_id, verify_original_media,
    read_json, write_json,
)

DESIGN = "DAHXbMwp7YM"


@pytest.fixture
def state():
    registry = new_registry()
    queue = new_queue()
    register_archive(registry, design_id=DESIGN, title="D&G Dresses 2026",
                     page_count=80, category="dresses")
    return registry, queue


def test_persisted_registry_has_actual_canva_archive():
    registry = read_json("bridge/data/archives.json")
    queue = read_json("bridge/data/queue.json")
    assert registry["archives"][DESIGN]["page_count"] == 80
    assert registry["archives"]["DAHav7Hja-g"]["category"] == "lingerie_bras"
    assert queue["schema_version"] == 1
    assert isinstance(queue["items"], dict)
    for key, record in queue["items"].items():
        assert record["selection_id"] == key
        assert record["final_approved"] is False or record["status"] == "completed"
        assert record["status"] in {
            "metadata_pending", "needs_original_media", "ready_for_abc",
            "in_progress", "completed", "blocked",
        }


def test_idempotent_multi_day_selection_and_deduplication(state):
    registry, queue = state
    first = add_selection(registry, queue, design_id=DESIGN, page_number=12)
    second = add_selection(registry, queue, design_id=DESIGN, page_number=25)
    same = add_selection(registry, queue, design_id=DESIGN, page_number=12)
    assert first == same
    assert first["selection_id"] == "CANVA-DAHXbMwp7YM-P0012"
    assert second["selection_id"] == "CANVA-DAHXbMwp7YM-P0025"
    assert len(queue["items"]) == 2
    assert all(not x["final_approved"] for x in queue["items"].values())


def test_invalid_pages_unknown_archive_or_design_id_fail_closed(state):
    registry, queue = state
    for page in [0, 81, -2, True, 2.4]:
        with pytest.raises(BridgeError):
            add_selection(registry, queue, design_id=DESIGN, page_number=page)
    with pytest.raises(BridgeError):
        add_selection(registry, queue, design_id="DAHav7Hja-g", page_number=1)
    with pytest.raises(BridgeError):
        selection_id("not-valid", 3)
    assert not queue["items"]


def test_capture_actual_canva_page_metadata_but_no_fake_originals(state):
    registry, queue = state
    item = add_selection(registry, queue, design_id=DESIGN, page_number=12)
    item = capture_slide(queue, item["selection_id"], page_id="PBB309JRJczqtlP7",
                         visible_text="$2,495",
                         source_assets=[{"asset_id": "MAHYCoi9mVc",
                                         "filename": "SCR-20260918-ecnx.png",
                                         "width": 1476, "height": 736}])
    assert item["status"] == "needs_original_media"
    assert not item["original_media_verified"]
    assert item["source_assets"][0]["original_file_path"] is None
    with pytest.raises(BridgeError):
        create_codex_job(item)


def test_reject_duplicate_asset_metadata_and_persist(tmp_path, state):
    registry, queue = state
    item = add_selection(registry, queue, design_id=DESIGN, page_number=12)
    dup = [{"asset_id": "MAHYCoi9mVc", "width": 1476, "height": 736}] * 2
    with pytest.raises(BridgeError):
        capture_slide(queue, item["selection_id"], page_id="PBB309JRJczqtlP7",
                      visible_text=None, source_assets=dup)
    path = tmp_path / "queue.json"
    write_json(path, queue)
    assert read_json(path) == queue


def test_real_hash_gate_allows_job_only_if_original_verified(tmp_path, state):
    registry, queue = state
    item = add_selection(registry, queue, design_id=DESIGN, page_number=12)
    key = item["selection_id"]
    capture_slide(queue, key, page_id="PBB309JRJczqtlP7",
                  visible_text="$2,495",
                  source_assets=[{"asset_id": "MAHYCoi9mVc",
                                  "filename": "photo.png",
                                  "width": 1476, "height": 736}])
    assert verify_original_media(queue, key, root=tmp_path)["status"] == "needs_original_media"
    original = tmp_path / "original.png"
    Image.new("RGB", (1476, 736), (240, 240, 240)).save(original, "PNG")
    rec = queue["items"][key]["source_assets"][0]
    rec["original_file_path"] = "original.png"
    rec["original_sha256"] = hashlib.sha256(original.read_bytes()).hexdigest()
    rec["source_state"] = "ORIGINAL_VERIFIED"
    verified = verify_original_media(queue, key, root=tmp_path)
    assert verified["status"] == "ready_for_abc"
    job = create_codex_job(verified)
    assert job["required_views"] == ["front", "true_side", "three_quarter", "back"]
    assert len(job["required_sections"]) == 18
    assert job["final_approval_requires_user"]
    assert job["factory_ready_requires_physical_measurements"]
    assert queue["items"][key]["final_approved"] is False
    rec["original_sha256"] = "invalid-hash"
    with pytest.raises(BridgeError):
        verify_original_media(queue, key, root=tmp_path)


def test_reject_path_traversal(state, tmp_path):
    registry, queue = state
    item = add_selection(registry, queue, design_id=DESIGN, page_number=12)
    key = item["selection_id"]
    capture_slide(queue, key, page_id="PBB309JRJczqtlP7",
                  visible_text=None,
                  source_assets=[{"asset_id": "MAHYCoi9mVc", "width": 2, "height": 2}])
    source = queue["items"][key]["source_assets"][0]
    source["original_file_path"] = "../../etc/passwd"
    source["original_sha256"] = "deadbeef"
    source["source_state"] = "ORIGINAL_VERIFIED"
    with pytest.raises(BridgeError):
        verify_original_media(queue, key, root=tmp_path)
