"""Official Canva Connect REST export adapter.

Not enabled by the linked ChatGPT Canva session. Requires separate, user-authorized
Canva OAuth access token provided to the Codex cloud environment through a secret
manager. The exported PPTX can contain compressed/re-encoded images: validate
each reference and NEVER claim the original upload bytes were preserved.
"""
from __future__ import annotations

import io
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image, UnidentifiedImageError

from .queue import BridgeError, validate_design_id

API = "https://api.canva.com/rest/v1"
ALLOWED_EXPORT_HOSTS = {"export-download.canva.com", "document-export.canva.com"}
MAX_PPTX_BYTES = 150 * 1024 * 1024
MAX_IMAGE_BYTES = 50 * 1024 * 1024


def create_export_payload(design_id: str, pages: list[int]) -> dict:
    validate_design_id(design_id)
    if not pages or any(type(page) is not int or page < 1 for page in pages):
        raise BridgeError("Explicit positive Canva page numbers are required")
    unique = list(dict.fromkeys(pages))
    return {"design_id": design_id, "format": {"type": "pptx", "pages": unique}}


def require_oauth_token() -> str:
    token = os.environ.get("CANVA_ACCESS_TOKEN", "").strip()
    if not token:
        raise BridgeError(
            "CANVA_OAUTH_CONNECTION_REQUIRED: This Codex environment has no "
            "authorized Canva access token. Do not use private Canva share URLs "
            "or guess credentials."
        )
    return token


def api_json(method: str, path: str, token: str, payload: dict | None = None,
             *, opener=None) -> dict:
    if method not in {"GET", "POST"} or not path.startswith("/") or "://" in path:
        raise BridgeError("Invalid official Canva API request")
    opener = opener or urllib.request.urlopen
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        API + path,
        data=body,
        method=method,
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
        },
    )
    try:
        with opener(req, timeout=35) as response:
            obj = json.loads(response.read(1_000_000).decode("utf-8"))
    except (urllib.error.HTTPError, urllib.error.URLError) as exc:
        raise BridgeError(
            "Canva API request unsuccessful. Verify OAuth scopes, permissions, "
            "and rate limits; do not expose access tokens."
        ) from exc
    if not isinstance(obj, dict):
        raise BridgeError("Unexpected Canva export API response")
    return obj


def start_export(design_id: str, pages: list[int], token: str, *, opener=None) -> dict:
    obj = api_json("POST", "/exports", token,
                   create_export_payload(design_id, pages), opener=opener)
    job = obj.get("job")
    if not isinstance(job, dict) or job.get("status") not in {"success", "in_progress", "failed"}:
        raise BridgeError("Canva did not return a valid export job")
    return job


def poll_export(job_id: str, token: str, *, opener=None) -> dict:
    if not isinstance(job_id, str) or not (3 <= len(job_id) <= 128) or not all(
        x.isalnum() or x in "-_" for x in job_id
    ):
        raise BridgeError("Invalid Canva export job ID")
    obj = api_json("GET", "/exports/" + job_id, token, opener=opener)
    job = obj.get("job")
    if not isinstance(job, dict):
        raise BridgeError("Canva export job missing")
    return job


def wait_for_export(job: dict, token: str, *, opener=None,
                    max_polls: int = 20, delay_seconds: float = 2.0) -> dict:
    for index in range(max_polls + 1):
        status = job.get("status")
        if status == "success":
            urls = job.get("urls")
            if not isinstance(urls, list) or len(urls) != 1:
                raise BridgeError("Expected exactly one PPTX export URL")
            return job
        if status == "failed":
            code = (job.get("error") or {}).get("code", "unknown")
            raise BridgeError("Canva export failed: " + str(code))
        if status != "in_progress" or index >= max_polls:
            raise BridgeError("Canva export incomplete; retry without inventing media")
        time.sleep(delay_seconds)
        job = poll_export(job.get("id", ""), token, opener=opener)
    raise BridgeError("Canva export timeout")


def validate_export_url(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_EXPORT_HOSTS:
        raise BridgeError("Unexpected Canva export host")
    if parsed.username or parsed.password:
        raise BridgeError("Credentials in export URL are prohibited")
    return url


def fetch_pptx_bytes(url: str, *, opener=None) -> bytes:
    validate_export_url(url)
    opener = opener or urllib.request.urlopen
    req = urllib.request.Request(url, headers={"User-Agent": "ABC-Couture-Reference-Bridge/1.0"})
    try:
        with opener(req, timeout=90) as resp:
            output = resp.read(MAX_PPTX_BYTES + 1)
    except (urllib.error.HTTPError, urllib.error.URLError) as exc:
        raise BridgeError("Canva export download failed") from exc
    if len(output) > MAX_PPTX_BYTES:
        raise BridgeError("Canva PPTX exceeds allowed file limit")
    if not zipfile.is_zipfile(io.BytesIO(output)):
        raise BridgeError("Canva did not return a valid PPTX ZIP container")
    with zipfile.ZipFile(io.BytesIO(output)) as archive:
        if "ppt/presentation.xml" not in archive.namelist():
            raise BridgeError("PPTX presentation part missing")
    return output


def extract_pptx_references(pptx: bytes, output_dir: Path) -> dict:
    """Extract true embedded media from a Canva-exported PPTX, not thumbnails.

    Media is *not* cryptographically guaranteed identical to Canva uploads.
    Never mark ORIGINAL_VERIFIED or READY_FOR_ABC here.
    """
    import hashlib

    base = Path(output_dir).resolve()
    base.mkdir(parents=True, exist_ok=True)
    pictures = []
    slides = []
    with zipfile.ZipFile(io.BytesIO(pptx)) as source:
        items = source.infolist()
        if len(items) > 1500:
            raise BridgeError("Unexpectedly large PPTX structure")
        for info in items:
            name = info.filename
            if name.startswith("ppt/media/") and not name.endswith("/"):
                if info.file_size > MAX_IMAGE_BYTES:
                    raise BridgeError("Oversized embedded PPTX image")
                payload = source.read(info)
                if len(payload) > MAX_IMAGE_BYTES:
                    raise BridgeError("Oversized extracted image")
                try:
                    with Image.open(io.BytesIO(payload)) as photo:
                        photo.load()
                        width, height = photo.size
                        fmt = photo.format
                except (UnidentifiedImageError, OSError) as exc:
                    raise BridgeError("PPTX media is not a readable image") from exc
                digest = hashlib.sha256(payload).hexdigest()
                extension = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp",
                             "TIFF": ".tif"}.get(fmt)
                if not extension:
                    raise BridgeError("Unsupported embedded image format")
                filename = digest[:20] + extension
                (base / filename).write_bytes(payload)
                pictures.append({
                    "filename": filename,
                    "sha256": digest,
                    "width": width,
                    "height": height,
                    "bytes": len(payload),
                    "provenance": "CANVA_EXPORTED_PPTX_MEDIA / ORIGINAL_UNVERIFIED",
                })
            if name.startswith("ppt/slides/slide") and name.endswith(".xml"):
                try:
                    root = ET.fromstring(source.read(info))
                    words = [n.text for n in root.iter() if n.tag.endswith("}t") and n.text]
                except ET.ParseError as exc:
                    raise BridgeError("Malformed PPTX slide XML") from exc
                slides.append({"pptx_part": name, "visible_text": " ".join(words)})
    if not pictures:
        raise BridgeError("No embedded reference images found in PPTX")
    return {
        "reference_status": "EXPORT_MEDIA_INSPECTED / SOURCE_PIXEL_IDENTITY_UNVERIFIED",
        "media_count": len(pictures),
        "media": pictures,
        "slides": sorted(slides, key=lambda s: s["pptx_part"]),
        "warning": (
            "Canva PPTX export may re-encode or downsample uploaded photographs. "
            "Do not claim these bytes are the original Canva upload, and do "
            "not mark production-ready without source-fidelity review."
        ),
    }


def export_selected_slides(design_id: str, pages: list[int], output_dir: Path,
                           *, token: str | None = None, opener=None) -> dict:
    """Only runs when user-authorized OAuth is configured in the cloud."""
    token = token if token is not None else require_oauth_token()
    job = start_export(design_id, pages, token, opener=opener)
    job = wait_for_export(job, token, opener=opener)
    payload = fetch_pptx_bytes(job["urls"][0], opener=opener)
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "reference-export.pptx").write_bytes(payload)
    manifest = extract_pptx_references(payload, directory / "embedded_media")
    (directory / "reference-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return manifest
