"""ABC START: a single, additive input route for the EXISTING ABC Couture Engine.

An attached garment PDF, one or more photos, a photo folder, or an editable
slide PPTX enters the same source-evidence handoff. The authoritative 18-section
Italian protocol, fixed layout reference and original artwork locks are never
modified. When an actual illustration or pattern provider is unavailable,
deliver source-backed A3 REVIEW files, never a counterfeit ABC-FINAL dossier.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import posixpath
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import fitz
from PIL import Image

from .abc_source_handoff import PROTOCOL_SHA, digest, make_pdf, run as run_source_pdf
from .abc_chat_handoff import resolve_attachment_manifest, ChatSourceError
from .abc_visual_reference import validate_corpus, VisualReferenceError
from .abc_structural_reference import validate as validate_structural_reference, StructuralReferenceError
from .abc_production_handoff import prepare_production_jobs, ProductionHandoffError

ROOT = Path(__file__).resolve().parents[1]
FORMATS = {".pdf", ".pptx", ".png", ".jpg", ".jpeg", ".webp"}
PHOTOS = FORMATS - {".pdf", ".pptx"}
BLIP = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
TEXT = "{http://schemas.openxmlformats.org/drawingml/2006/main}t"
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
RS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"


class InputError(ValueError):
    """A specific, recoverable source-input problem."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _safe(value: object) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", str(value or "look")).strip("_")[:55] or "look"


def _relmap(archive: zipfile.ZipFile, part: str) -> dict:
    folder, filename = posixpath.split(part)
    rels_path = posixpath.join(folder, "_rels", filename + ".rels")
    if rels_path not in archive.namelist():
        return {}
    result = {}
    for item in ET.fromstring(archive.read(rels_path)):
        if item.tag != RS + "Relationship" or item.get("TargetMode") == "External":
            continue
        target = item.get("Target") or ""
        if not target or target.startswith(("http:", "https:", "file:")):
            continue
        if target.startswith("/"):
            resolved = posixpath.normpath(target.lstrip("/"))
        else:
            resolved = posixpath.normpath(posixpath.join(folder, target))
        if resolved.startswith("../"):
            continue
        result[item.get("Id")] = resolved
    return result


def _pptx_slides(archive: zipfile.ZipFile) -> list[str]:
    try:
        data = ET.fromstring(archive.read("ppt/presentation.xml"))
    except (KeyError, ET.ParseError) as exc:
        raise InputError("PPTX missing valid presentation.xml") from exc
    relationship = _relmap(archive, "ppt/presentation.xml")
    slides = []
    for entry in data.findall(".//" + P + "sldId"):
        resolved = relationship.get(entry.get(RID))
        if not resolved or resolved not in archive.namelist():
            raise InputError("PPTX slide relationship missing or invalid")
        slides.append(resolved)
    if not slides:
        raise InputError("PPTX contains no slides")
    return slides


def _extract_photo(data: bytes, output: Path, *, look: str, index: int,
                   source_page: int, source_kind: str) -> dict:
    if len(data) > 50_000_000:
        raise InputError("Source image exceeds 50 MB safety limit")
    try:
        with Image.open(io.BytesIO(data)) as im:
            im.verify()
        with Image.open(io.BytesIO(data)) as im:
            width, height, fmt = (*im.size, im.format)
    except Exception as exc:
        raise InputError("Unreadable source image file") from exc
    extension = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}.get(fmt)
    if extension is None:
        raise InputError("Use JPEG, PNG or WebP for source images")
    name = f"{index:03d}_{_sha(data)[:16]}.{extension}"
    destination = output / f"{look}_{_safe(look)}" / "source_photos" / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    if digest(destination) != _sha(data):
        raise InputError("Source image write checksum mismatch")
    return {
        "source_page": source_page,
        "width_px": width, "height_px": height,
        "sha256": _sha(data), "source_kind": source_kind,
        "extension": extension, "relative_path": destination.relative_to(output).as_posix(),
        "placements": [],
    }


def _blank_product(number: int, name: str, pages: list[int], category: str = "TBC") -> dict:
    return {
        "look_id": f"ABC-SRC-{number:03d}",
        "product_identity": {
            "brand": "TBC", "name": name or "UNIDENTIFIED / TBC",
            "sku": None, "variant": None, "category_source": category,
            "currency": None, "price": None,
        },
        "page_numbers": pages, "original_images": [],
        "source_evidence_status": "EXTRACTED_SOURCE_BYTES_VERIFIED",
        "four_view_status": "NOT_GENERATED",
        "technical_status": "NOT_GENERATED",
        "dossier_status": "SOURCE_REVIEW_ONLY",
        "release": "NOT APPROVED",
    }


def _read_pptx(src: Path, evidence: Path, *, selected_page: int | None) -> list[dict]:
    with zipfile.ZipFile(src) as archive:
        if archive.testzip() is not None:
            raise InputError("PPTX ZIP integrity check failed")
        if len(archive.infolist()) > 3500:
            raise InputError("PPTX has an unsafe number of ZIP members")
        slides = _pptx_slides(archive)
        if selected_page:
            if 1 <= selected_page <= len(slides):
                choices = [(selected_page, slides[selected_page - 1])]
            elif len(slides) == 1:
                # Exported single-page working copy for a selected source page.
                choices = [(selected_page, slides[0])]
            else:
                raise InputError(f"Selected page {selected_page} not present in {len(slides)}-slide PPTX")
        else:
            choices = list(enumerate(slides, 1))
        products = []
        for page_number, slide_path in choices:
            slide = ET.fromstring(archive.read(slide_path))
            labels = [t.text.strip() for t in slide.iter(TEXT) if t.text and t.text.strip()]
            name = next((t[:125] for t in labels if len(t) > 2
                         and not t.lower().startswith(("project 26", "page ", "source:"))),
                        f"Slide {page_number} / name TBC")
            product = _blank_product(len(products) + 1, name, [page_number])
            rels = _relmap(archive, slide_path)
            images = []
            seen = set()
            for picture in slide.iter(P + "pic"):
                ref = next((node.get(EMBED) for node in picture.iter(BLIP) if node.get(EMBED)), None)
                path = rels.get(ref)
                if not path or not path.startswith("ppt/media/") or path in seen:
                    continue
                seen.add(path)
                if path not in archive.namelist():
                    raise InputError("Broken slide image relationship")
                raw = archive.read(path)
                images.append(_extract_photo(
                    raw, evidence, look=product["look_id"], index=len(images) + 1,
                    source_page=page_number,
                    source_kind="PPTX_SLIDE_EMBEDDED_BYTES_VERIFIED_NOT_WEBSITE_MASTER"))
            if not images:
                raise InputError(f"Slide {page_number} contains no directly embedded pictures")
            product["original_images"] = images
            products.append(product)
        return products


def _read_photos(src: Path, evidence: Path) -> list[dict]:
    if src.is_file():
        groups = [(src.stem, [src])]
    else:
        children = sorted(p for p in src.iterdir() if not p.name.startswith("."))
        dirs = [p for p in children if p.is_dir() and any(
            f.is_file() and f.suffix.lower() in PHOTOS for f in p.iterdir())]
        if dirs:
            groups = [(p.name, sorted(f for f in p.iterdir()
                                     if f.is_file() and f.suffix.lower() in PHOTOS))
                      for p in dirs]
            # Do not silently discard ungrouped photographs.
            root_files = [p for p in children if p.is_file() and p.suffix.lower() in PHOTOS]
            if root_files:
                raise InputError("Mixed root images and look folders: group all images consistently")
        else:
            files = [p for p in children if p.is_file() and p.suffix.lower() in PHOTOS]
            if not files:
                raise InputError("No readable source photos were supplied")
            groups = [(src.name, files)]
    products = []
    for title, files in groups:
        product = _blank_product(len(products) + 1, title, list(range(1, len(files) + 1)))
        product["original_images"] = [
            _extract_photo(file.read_bytes(), evidence, look=product["look_id"],
                           index=i, source_page=i,
                           source_kind="USER_SUPPLIED_IMAGE_BYTES_VERIFIED")
            for i, file in enumerate(files, 1)
        ]
        products.append(product)
    return products


def find_source(*, cwd: Path = ROOT, input_dir: Path | None = None) -> Path:
    env = os.environ.get("ABC_INPUT_PATH")
    if env:
        candidate = Path(env).expanduser()
        if not candidate.exists():
            raise InputError("ABC_INPUT_PATH does not exist")
        return candidate
    roots = ([input_dir] if input_dir else [
        cwd / "incoming", cwd / "inputs", cwd / "uploads",
        Path(os.environ["ABC_INPUT_DIR"]) if os.environ.get("ABC_INPUT_DIR") else None,
        Path("/mnt/data"),
    ])
    for candidate in roots:
        if not candidate or not candidate.is_dir():
            continue
        files = sorted(p for p in candidate.iterdir()
                       if p.is_file() and p.suffix.lower() in FORMATS)
        pdfs = [p for p in files if p.suffix.lower() in {".pdf", ".pptx"}]
        if len(pdfs) == 1 and len(files) == 1:
            return pdfs[0]
        if len(pdfs) == 0 and files and all(p.suffix.lower() in PHOTOS for p in files):
            return candidate
        if len(files) > 1 or len(pdfs) > 1:
            raise InputError("Multiple possible attachments; Codex must pass the exact --source file: "
                             + ", ".join(p.name for p in files))
    raise InputError("No attached PDF/PPTX/photo found. Attach a source file and say ABC START.")


def _write_index(manifest: dict, evidence: Path) -> None:
    (evidence / "SOURCE_EVIDENCE_MANIFEST.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (evidence / "PRODUCT_INDEX.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["look_id", "source_pages", "name", "sku", "image_count", "release"])
        for product in manifest["products"]:
            writer.writerow([product["look_id"], ";".join(map(str, product["page_numbers"])),
                             product["product_identity"]["name"], "",
                             len(product["original_images"]), "NOT APPROVED"])


def _existing_selection(selection: str) -> dict:
    queue = ROOT / "bridge/data/queue.json"
    value = json.loads(queue.read_text(encoding="utf-8"))
    match = value.get("items", {}).get(selection)
    if not match:
        raise InputError(f"Unknown Canva selection ID: {selection}")
    return match


def run(source: str | Path | None, output: str | Path, *,
        selection_id: str | None = None, input_dir: Path | None = None,
        attachment_manifest: Path | None = None,
        expected_source_sha256: str | None = None) -> dict:
    entry = _existing_selection(selection_id) if selection_id else None
    if source is None and attachment_manifest is None:
        current_manifest = os.environ.get("ABC_CURRENT_ATTACHMENT_MANIFEST")
        if current_manifest:
            attachment_manifest = Path(current_manifest)
    if attachment_manifest is not None:
        if source is not None:
            raise InputError("Specify either --source or --attachment-manifest, not both")
        source = resolve_attachment_manifest(attachment_manifest)
    if source is None:
        try:
            source = find_source(input_dir=input_dir)
        except InputError as exc:
            if entry and not entry.get("original_media_verified"):
                return {
                    "status": "BLOCKED_CANVA_SOURCE_BYTES",
                    "selection_id": selection_id, "source_assets_known": len(entry.get("source_assets") or []),
                    "reason": "Canva asset metadata exists, but no authenticated source image bytes are in Codex.",
                    "next_action": "Provide the authorized exported slide PPTX/PDF or actual source photos; "
                                   "then say ABC START again. Original Canva designs remain unchanged.",
                }
            raise exc
    src, out = Path(source).expanduser().resolve(), Path(output).expanduser().resolve()
    if not src.exists():
        raise InputError(f"Input source does not exist: {src}")
    if out.exists() and any(out.iterdir()):
        raise FileExistsError("Refuse to overwrite earlier ABC work; choose an empty output folder")
    if src == out or src.is_relative_to(out) or out.is_relative_to(src):
        raise InputError("Input/output must be distinct; source photographs remain immutable")
    if expected_source_sha256:
        if not re.fullmatch(r"[0-9a-fA-F]{64}", expected_source_sha256):
            raise InputError("Expected source SHA-256 must be exactly 64 hexadecimal characters")
        if not src.is_file():
            raise InputError("Expected source SHA-256 can only pin a single source file")
        if digest(src).lower() != expected_source_sha256.lower():
            raise InputError("Source reference SHA-256 mismatch: refusing a changed or substituted file")
    protocol = ROOT / "protocol/source/ABC_Protocol_original.pdf"
    if not protocol.is_file() or digest(protocol) != PROTOCOL_SHA:
        raise InputError("Unchanged authoritative Italian ABC Protocol missing or altered")
    # One immutable reference library for all new products, never the product source.
    # Guard against missing/corrupt visual examples before any new output is created.
    validate_corpus(ROOT)
    structural_reference = validate_structural_reference(ROOT)
    if src.is_file() and src.suffix.lower() == ".pdf":
        report = run_source_pdf(src, out, root=ROOT,
                                expected_source_sha256=expected_source_sha256)
        manifest_path = out / "evidence/SOURCE_EVIDENCE_MANIFEST.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        if src.is_file() and src.suffix.lower() not in FORMATS:
            raise InputError("Only PDF, PPTX, JPEG, PNG and WebP are supported")
        out.mkdir(parents=True, exist_ok=True)
        evidence = out / "evidence"
        evidence.mkdir()
        if src.is_file() and src.suffix.lower() == ".pptx":
            products = _read_pptx(src, evidence,
                                  selected_page=entry["page_number"] if entry else None)
        else:
            products = _read_photos(src, evidence)
        if not products or any(not x["original_images"] for x in products):
            raise InputError("No actual source image bytes were found")
        manifest = {
            "schema_version": 1, "mode": "ABC_START_SINGLE_ENGINE",
            "source_input_name": src.name, "source_input_sha256": digest(src) if src.is_file() else None,
            "product_count": len(products), "products": products,
            "source_authorities": {
                "protocol": "Original Italian 18-section ABC Protocol",
                "structural_reference": structural_reference["path"],
                "structural_reference_sha256": structural_reference["sha256"],
                "product_facts": "Only supplied input files",
            },
            "production_note": "Actual source bytes preserved; fashion illustrations/patterns not automatically generated.",
        }
        _write_index(manifest, evidence)
        pdf = out / "ABC_Source_Review_NOT_APPROVED.pdf"
        pages = make_pdf(manifest, evidence, pdf)
        report = {
            "looks": len(products), "pdf_pages": pages,
            "original_pdf_embedded_photos": sum(len(p["original_images"]) for p in products),
            "protocol_sha256": PROTOCOL_SHA, "source_sha256": digest(src) if src.is_file() else None,
            "four_view": "NOT_GENERATED", "technical_patterns": "NOT_VERIFIED",
            "final_release": "BLOCKED / NOT APPROVED",
        }
        (out / "ABC_Source_QC.json").write_text(json.dumps(report, indent=2) + "\n")
        archive = out / "ABC_Source_Review_NOT_APPROVED.zip"
        with zipfile.ZipFile(archive, "w", allowZip64=True, compression=zipfile.ZIP_DEFLATED) as z:
            for p in (pdf, out / "ABC_Source_QC.json", *evidence.rglob("*")):
                if p.is_file():
                    z.write(p, p.relative_to(out).as_posix())
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:
                raise InputError("Result ZIP failed integrity check")
    if entry:
        (out / "CANVA_SELECTION_CONTEXT.json").write_text(json.dumps({
            "selection_id": selection_id, "design_id": entry["design_id"],
            "page_number": entry["page_number"],
            "queue_status_unchanged": entry["status"],
            "original_canva_media_verified": entry["original_media_verified"],
            "warning": "Attaching a PPTX or screenshots does not prove they are the original Canva upload bytes."
        }, indent=2) + "\n")
    # Every output additionally contains a one-look PDF with its own accurate
    # cover and index. The combined review stays available for multi-look inputs.
    evidence = out / "evidence"
    individual_pdfs = []
    for product in manifest["products"]:
        leaf = out / (product["look_id"] + "_" +
                      _safe(product["product_identity"].get("name")) +
                      "_REVIEW_NOT_APPROVED.pdf")
        make_pdf({"products": [product]}, evidence, leaf)
        individual_pdfs.append(leaf)
    # Convert the verified source record into a look-specific, structured
    # execution contract for the existing Codex couture/technical production
    # stages. A job manifest is NOT generated art or a finished dossier.
    production_jobs = prepare_production_jobs(manifest, evidence, out, root=ROOT)
    delivery_zip = out / "ABC_Source_Review_NOT_APPROVED.zip"
    with zipfile.ZipFile(delivery_zip, "a", allowZip64=True,
                         compression=zipfile.ZIP_DEFLATED) as archive:
        for item in [*individual_pdfs, *production_jobs]:
            archive.write(item, item.relative_to(out).as_posix())
        context = out / "CANVA_SELECTION_CONTEXT.json"
        if context.is_file():
            archive.write(context, context.relative_to(out).as_posix())
    with zipfile.ZipFile(delivery_zip) as archive:
        if archive.testzip() is not None:
            raise InputError("Final ZIP integrity check failed")
    return {
        "status": "SOURCE_REVIEW_CREATED_NOT_FINAL",
        "input": str(src),
        "look_count": manifest["product_count"],
        "photo_count": sum(len(p["original_images"]) for p in manifest["products"]),
        "production_job_count": len(production_jobs),
        "production_jobs": [str(p) for p in production_jobs],
        "combined_pdf": str(out / "ABC_Source_Review_NOT_APPROVED.pdf"),
        "zip": str(out / "ABC_Source_Review_NOT_APPROVED.zip"),
        "selection_id": selection_id,
        "final_release": "BLOCKED / NOT APPROVED",
        "remaining": ["Four actual couture views", "Garment-specific verified technical drawings",
                      "18-section source-fidelity review and owner approval"],
    }


def main() -> int:
    p = argparse.ArgumentParser(description="ABC START: source PDF/PPTX or photos -> A3 source-backed review.")
    p.add_argument("--source", type=Path, default=None, help="Attached source file or image folder")
    p.add_argument("--input-dir", type=Path, default=None, help="Find source automatically here")
    p.add_argument("--attachment-manifest", type=Path, default=None,
                   help="Current-message JSON of accessible files; also read from ABC_CURRENT_ATTACHMENT_MANIFEST")
    p.add_argument("--selection-id", default=None, help="Known persistent Canva selection")
    p.add_argument("--expect-source-sha256", default=None,
                   help="Pin the exact supplied source file before processing")
    p.add_argument("--output", type=Path, default=Path("outputs/abc-start"))
    a = p.parse_args()
    try:
        result = run(a.source, a.output, selection_id=a.selection_id,
                     input_dir=a.input_dir, attachment_manifest=a.attachment_manifest,
                     expected_source_sha256=a.expect_source_sha256)
        print(json.dumps(result, indent=2))
        return 2 if result["status"].startswith("BLOCKED") else 0
    except (InputError, ChatSourceError, StructuralReferenceError, ProductionHandoffError, FileExistsError, ValueError, OSError, zipfile.BadZipFile) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
