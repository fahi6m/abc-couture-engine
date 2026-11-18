"""Persistent, auditable Canva-to-ABC selection queue (standard library only).

This bridge does not authenticate to Canva: a connected assistant records
verified metadata and places selections into GitHub. Original media is required
before a selection may enter the couture production pipeline.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from PIL import Image, UnidentifiedImageError
from copy import deepcopy
from pathlib import Path

DESIGN_ID_RE = re.compile(r"^D[A-Za-z0-9_-]{10}$")
EVIDENCE_STATES = {"OBSERVED", "INFERRED / TBC", "PROPOSED / TBC",
                   "UNSEEN / TBC", "LAB MUST CONFIRM"}
VALID_STATUSES = {
    "metadata_pending", "needs_original_media", "ready_for_abc",
    "in_progress", "completed", "blocked",
}
SCHEMA_VERSION = 1


class BridgeError(ValueError):
    pass


def new_registry() -> dict:
    return {"schema_version": SCHEMA_VERSION, "archives": {}}


def new_queue() -> dict:
    return {"schema_version": SCHEMA_VERSION, "items": {}}


def read_json(path: str | Path) -> dict:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("schema_version") != SCHEMA_VERSION:
        raise BridgeError("Unsupported bridge JSON schema")
    return value


def write_json(path: str | Path, value: dict) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    temporary = target.with_name(target.name + ".tmp")
    temporary.write_text(data, encoding="utf-8")
    os.replace(temporary, target)


def validate_design_id(design_id: str) -> str:
    if not isinstance(design_id, str) or not DESIGN_ID_RE.fullmatch(design_id):
        raise BridgeError("Invalid Canva design ID")
    return design_id


def selection_id(design_id: str, page_number: int) -> str:
    validate_design_id(design_id)
    if type(page_number) is not int or page_number < 1:
        raise BridgeError("Page number must be a positive integer")
    return f"CANVA-{design_id}-P{page_number:04d}"


def register_archive(registry: dict, *, design_id: str, title: str,
                     page_count: int, category: str = "unknown") -> dict:
    validate_design_id(design_id)
    if not isinstance(title, str) or not title.strip():
        raise BridgeError("Archive title required")
    if type(page_count) is not int or page_count < 1:
        raise BridgeError("Page count must come from Canva metadata")
    if not isinstance(category, str) or not category.strip():
        raise BridgeError("Category name required")
    archive = {
        "design_id": design_id,
        "title": title.strip(),
        "page_count": page_count,
        "category": category.strip(),
        "reference_type": "canva_presentation",
        "media_export_connected": False,
    }
    existing = registry.setdefault("archives", {}).get(design_id)
    if existing and existing != archive:
        # Keep the version already recorded; updates require an explicit review.
        raise BridgeError("Archive definition conflict: review before changing it")
    registry["archives"][design_id] = archive
    return archive


def add_selection(registry: dict, queue: dict, *,
                  design_id: str, page_number: int) -> dict:
    archives = registry.get("archives", {})
    archive = archives.get(validate_design_id(design_id))
    if not archive:
        raise BridgeError("Archive not registered")
    if type(page_number) is not int or not 1 <= page_number <= archive["page_count"]:
        raise BridgeError("Slide number outside registered archive")
    key = selection_id(design_id, page_number)
    items = queue.setdefault("items", {})
    if key in items:
        # No duplicates and no resetting completed work to pending.
        return deepcopy(items[key])
    record = {
        "selection_id": key,
        "archive_title": archive["title"],
        "garment_category": archive["category"],
        "design_id": design_id,
        "page_number": page_number,
        "page_id": None,
        "visible_text": None,
        "source_assets": [],
        "status": "metadata_pending",
        "original_media_verified": False,
        "four_view_illustration_verified": False,
        "factory_pattern_ready": False,
        "final_approved": False,
    }
    items[key] = record
    return deepcopy(record)


def capture_slide(queue: dict, selection_key: str, *,
                  page_id: str, visible_text: str | None,
                  source_assets: list[dict]) -> dict:
    record = queue.get("items", {}).get(selection_key)
    if not record:
        raise BridgeError("Selection ID not found")
    if record["status"] in {"in_progress", "completed"}:
        raise BridgeError("Do not mutate an active or completed selection")
    if not isinstance(page_id, str) or not page_id.startswith("PB"):
        raise BridgeError("A real Canva page ID is required")
    if visible_text is not None and not isinstance(visible_text, str):
        raise BridgeError("Text must be a string or null")
    if not isinstance(source_assets, list):
        raise BridgeError("Source assets must be a list")
    ids = set()
    clean = []
    for asset in source_assets:
        asset_id = asset.get("asset_id")
        width = asset.get("width")
        height = asset.get("height")
        if (not isinstance(asset_id, str) or not asset_id.startswith("MA")
                or asset_id in ids or type(width) is not int
                or type(height) is not int or width <= 0 or height <= 0):
            raise BridgeError("Invalid or duplicate Canva asset metadata")
        ids.add(asset_id)
        clean.append({
            "asset_id": asset_id,
            "filename": str(asset.get("filename") or "unknown"),
            "native_width_px": width,
            "native_height_px": height,
            "original_file_path": None,
            "original_sha256": None,
            "source_state": "CANVA_METADATA_ONLY",
        })
    record["page_id"] = page_id
    record["visible_text"] = visible_text
    record["source_assets"] = clean
    record["status"] = "needs_original_media"
    record["original_media_verified"] = False
    return deepcopy(record)


def verify_original_media(queue: dict, selection_key: str, *, root: Path) -> dict:
    """Only mark ready when every expected original asset is present and hashed.

    The caller supplies actual files exported via an authorized Canva OAuth
    export or another traceable original-file source. Preview thumbnails and
    screenshots must never satisfy this gate.
    """
    record = queue.get("items", {}).get(selection_key)
    if not record:
        raise BridgeError("Selection ID not found")
    if record["status"] in {"in_progress", "completed"}:
        raise BridgeError("Do not modify completed or active jobs")
    assets = record.get("source_assets", [])
    if not assets or not record.get("page_id"):
        raise BridgeError("Source metadata incomplete")
    checked = []
    base = Path(root).resolve()
    for asset in assets:
        relative = asset.get("original_file_path")
        if not relative:
            record["status"] = "needs_original_media"
            record["original_media_verified"] = False
            return deepcopy(record)
        source = (base / relative).resolve()
        if not source.is_relative_to(base) or not source.is_file():
            raise BridgeError("Original image absent or outside repository root")
        payload = source.read_bytes()
        if len(payload) < 100:
            raise BridgeError("Image file too small or empty")
        try:
            with Image.open(source) as photograph:
                photograph.load()
                if photograph.format not in {"PNG", "JPEG", "WEBP", "TIFF"}:
                    raise BridgeError("Unsupported original image format")
                if photograph.size != (asset["native_width_px"], asset["native_height_px"]):
                    raise BridgeError("Canva native image dimensions differ from the imported file")
        except (UnidentifiedImageError, OSError) as exc:
            raise BridgeError("Original reference image is corrupt or unreadable") from exc
        digest = hashlib.sha256(payload).hexdigest()
        if digest != asset.get("original_sha256"):
            raise BridgeError("Original image checksum mismatch")
        if asset.get("source_state") != "ORIGINAL_VERIFIED":
            raise BridgeError("An explicit original-source provenance check is required")
        checked.append(asset)
    if len(checked) == len(assets):
        record["status"] = "ready_for_abc"
        record["original_media_verified"] = True
    return deepcopy(record)


def create_codex_job(record: dict) -> dict:
    """Build a work order. The work order is NOT a completed dossier."""
    if record.get("status") != "ready_for_abc" or not record.get("original_media_verified"):
        raise BridgeError("Source images must be verified before ABC production")
    return {
        "schema_version": SCHEMA_VERSION,
        "job_id": record["selection_id"],
        "source_design_id": record["design_id"],
        "source_page_number": record["page_number"],
        "reference_assets": [a["original_file_path"] for a in record["source_assets"]],
        "protocol": "protocol/source/ABC_Protocol_original.pdf",
        "required_views": ["front", "true_side", "three_quarter", "back"],
        "required_sections": list(range(1, 19)),
        "final_approval_requires_user": True,
        "factory_ready_requires_physical_measurements": True,
        "instruction": (
            "Execute the original unchanged Italian ABC Protocol for this one "
            "garment. Preserve locked artwork. Mark unobserved facts TBC. "
            "Return A3 PDF, illustration, flats, concept patterns, QC and ZIP; "
            "never self-approve or substitute source photos for technical flats."
        ),
    }
