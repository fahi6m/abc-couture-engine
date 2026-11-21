"""ABC Couture: assemble REAL supplied/generated artwork into an A3 dossier review.

This is the final rendering stage of the EXISTING engine, not a second protocol
or an image generator. Six Claramae role pages plus a photographic cover are
created only from authenticated local images/SVGs and source-grounded registers.
No placeholder shapes, false artwork claims, silent image reuse or auto-approval.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

import fitz
from PIL import Image

from .abc_structural_reference import PAGE_ROLES, validate as validate_structure
from .abc_source_handoff import A3, PROTOCOL_SHA, digest
from .artwork_lock import verify_locked_artwork

ROOT = Path(__file__).resolve().parents[1]
COL = (0.14, 0.14, 0.14)
MUTED = (0.43, 0.43, 0.43)
MARGIN = 44
PAGE_W, PAGE_H = A3


class DossierAssemblyError(ValueError):
    pass


def _clean(value: object) -> str:
    return str(value or "TBC").encode("latin-1", "replace").decode("latin-1")


def _safe(value: object) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", str(value or "ABC")).strip("_")[:64] or "ABC"


def _checked(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise DossierAssemblyError("Asset path must be nonempty and relative to the manifest")
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise DossierAssemblyError("Asset missing or unsafe: " + relative)
    return path


def _verify_image(path: Path, sha: str | None = None) -> tuple[int, int]:
    if sha and digest(path) != sha:
        raise DossierAssemblyError("Source/artwork SHA-256 mismatch: " + path.name)
    with Image.open(path) as im:
        im.verify()
    with Image.open(path) as im:
        w, h = im.size
    if min(w, h) < 120:
        raise DossierAssemblyError("Native image too small to present: " + path.name)
    return w, h


def _check_svg(path: Path) -> fitz.Document:
    if path.stat().st_size > 15_000_000:
        raise DossierAssemblyError("Oversized editable SVG")
    raw = path.read_bytes()
    if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise DossierAssemblyError("External/entity SVG definitions prohibited")
    # PyMuPDF renders source SVG vectors as a PDF page without raster flattening.
    try:
        svg = fitz.open(stream=raw, filetype="svg")
        try:
            # show_pdf_page requires an actual PDF. Preserve SVG paths as vectors.
            doc = fitz.open(stream=svg.convert_to_pdf(), filetype="pdf")
        finally:
            svg.close()
        if len(doc) != 1:
            doc.close()
            raise DossierAssemblyError("Each SVG pattern must contain one canvas")
    except Exception as exc:
        raise DossierAssemblyError("SVG conversion failed: " + path.name) from exc
    return doc


def _text(page: fitz.Page, x: float, y: float, value: object, size: float = 11,
          *, strong=False, color=COL) -> None:
    page.insert_text((x, y), _clean(value)[:125], fontsize=size,
                     fontname="hebo" if strong else "helv", color=color)


def _box_text(page: fitz.Page, rect: fitz.Rect, text: object, size: float = 9) -> None:
    result = page.insert_textbox(rect, _clean(text), fontsize=size,
                                 lineheight=1.23, fontname="helv", color=COL)
    if result < 0:
        raise DossierAssemblyError("Text overflow: page " + str(page.number + 1))


def _header(page: fitz.Page, identity: dict, role: str, page_no: int, total: int) -> None:
    _text(page, 43, 38, "ABC / COUTURE ATELIER", 13, strong=True)
    _text(page, 43, 61, identity.get("name", "TBC"), 11)
    _text(page, 43, 79, f"{identity.get('brand','TBC')} | {identity.get('sku','TBC')} | {role}", 8.5, color=MUTED)
    page.draw_line((43, 88), (PAGE_W - 43, 88), color=(.67, .67, .67), width=.7)
    _text(page, 43, PAGE_H - 22, "ABC CANDIDATE / OWNER VISUAL + ATELIER REVIEW REQUIRED", 8, color=MUTED)
    _text(page, PAGE_W - 90, PAGE_H - 22, f"{page_no}/{total}", 8, color=MUTED)


def _new(doc: fitz.Document, identity: dict, role: str, n: int, total: int) -> fitz.Page:
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    _header(page, identity, role, n, total)
    return page


def _media(page: fitz.Page, path: Path, rect: fitz.Rect, *, sha: str | None = None) -> dict:
    if path.suffix.lower() == ".svg":
        vector = _check_svg(path)
        try:
            page.show_pdf_page(rect, vector, 0, keep_proportion=True)
            native = [round(vector[0].rect.width), round(vector[0].rect.height)]
            kind = "VECTOR_SVG"
        finally:
            vector.close()
        return {"path": str(path), "sha256": digest(path), "kind": kind,
                "native": native, "placement_pt": [round(rect.width), round(rect.height)]}
    dims = _verify_image(path, sha)
    page.insert_image(rect, filename=str(path), keep_proportion=True, overlay=True)
    # Effective resolution uses contain geometry, not inflated box size.
    scale = min(rect.width / dims[0], rect.height / dims[1])
    return {"path": str(path), "sha256": digest(path), "kind": "RASTER",
            "native": list(dims),
            "effective_ppi": round(72 / scale, 1),
            "placement_pt": [round(dims[0] * scale), round(dims[1] * scale)]}


def _path(manifest_root: Path, manifest: dict, key: str) -> Path:
    value = manifest.get(key)
    if not isinstance(value, str):
        raise DossierAssemblyError("Mandatory artwork missing: " + key)
    return _checked(manifest_root, value)


def _rows(json_path: Path, key: str = "rows") -> list:
    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise DossierAssemblyError("Invalid source register JSON: " + json_path.name) from exc
    values = data.get(key) if isinstance(data, dict) else None
    if not isinstance(values, list) or not values:
        raise DossierAssemblyError("Missing actual rows in register: " + json_path.name)
    return values


def _line_rows(page: fitz.Page, rows: list, *, start_y=140, end_y=748,
               prefix_field="code") -> None:
    if len(rows) > 20:
        raise DossierAssemblyError("Register too large for one legible A3 sheet; split as supplements")
    lead = min(35, (end_y - start_y) / max(1, len(rows)))
    if lead < 21:
        raise DossierAssemblyError("Register too dense")
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise DossierAssemblyError("Register rows must be records")
        y = start_y + i * lead
        page.draw_line((43, y + lead - 5), (PAGE_W - 43, y + lead - 5),
                       color=(.87, .87, .87), width=.45)
        first = str(row.get(prefix_field) or row.get("field") or f"{i+1:02d}")
        name = str(row.get("name_or_type") or row.get("value") or "TBC")
        status = str(row.get("verification_status") or row.get("status") or "TBC")
        _text(page, 49, y + 12, first[:24], 9, strong=True)
        _text(page, 240, y + 12, name[:90], 9)
        _text(page, 955, y + 12, status[:30], 8, color=MUTED)


def build(manifest_file: Path, output_dir: Path, *, root: Path = ROOT) -> dict:
    root = Path(root).resolve()
    manifest_file = Path(manifest_file).resolve()
    output_dir = Path(output_dir).resolve()
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError("Refuse to replace an existing ABC Dossier or owner review")
    # Verify permanent and locked authorities before validating current look.
    structural = validate_structure(root)
    spec = json.loads((root / "protocol/protocol_spec.json").read_text(encoding="utf-8"))
    if spec.get("source_sha256") != PROTOCOL_SHA:
        raise DossierAssemblyError("Italian ABC Protocol hash has changed")
    if digest(root / "protocol/source/ABC_Protocol_original.pdf") != PROTOCOL_SHA:
        raise DossierAssemblyError("Original Italian Protocol bytes have changed")
    verify_locked_artwork("abc_style_anchor")
    if not manifest_file.is_file():
        raise DossierAssemblyError("No real artwork manifest supplied")
    cfg = json.loads(manifest_file.read_text(encoding="utf-8"))
    if cfg.get("schema_version") != 1 or cfg.get("release_state") != "CANDIDATE_REVIEW":
        raise DossierAssemblyError("Missing explicit candidate-review provenance")
    if cfg.get("structural_reference_sha256") != structural["sha256"]:
        raise DossierAssemblyError("Six-page owner reference mismatch")
    if cfg.get("protocol_sha256") != PROTOCOL_SHA:
        raise DossierAssemblyError("Invalid protocol authority in garment manifest")
    identity = cfg.get("product") or {}
    if not identity.get("name") or not identity.get("sku"):
        raise DossierAssemblyError("Current garment name/SKU must be documented")
    base = manifest_file.parent
    four = _path(base, cfg, "four_view")
    technical = _path(base, cfg, "technical_flats")
    construction = _path(base, cfg, "workmanship")
    patterns = [_checked(base, item) for item in cfg.get("patterns", [])]
    if len(patterns) < 2 or any(x.suffix.lower() != ".svg" for x in patterns):
        raise DossierAssemblyError("At least two genuine editable concept pattern SVGs are required")
    materials = _rows(_path(base, cfg, "materials_register"))
    specrows = _rows(_path(base, cfg, "product_specification"))
    image_items = cfg.get("source_images") or []
    if not image_items:
        raise DossierAssemblyError("No original source photographs; cannot assemble dossier")
    photos = []
    for obj in image_items:
        if not isinstance(obj, dict) or not obj.get("sha256"):
            raise DossierAssemblyError("Every source photo requires a verified SHA-256")
        p = _checked(base, obj.get("path"))
        _verify_image(p, obj["sha256"])
        photos.append((p, obj["sha256"]))
    if digest(four) in {sha for _, sha in photos}:
        raise DossierAssemblyError("Four-view art cannot be a source photograph")
    for p in (four, technical, construction):
        if p.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".svg"}:
            raise DossierAssemblyError("Unsupported art format")
        if p.suffix.lower() == ".svg":
            _check_svg(p).close()
        else:
            _verify_image(p)
    for p in patterns:
        _check_svg(p).close()
    total = 7 + max(0, (len(photos) - 1) // 6)
    doc = fitz.open()
    placements = []
    look = cfg.get("look_id") or "ABC-LOOK"
    # Cover: original photo, product identity, and source integrity.
    page = _new(doc, identity, "ORIGINAL PHOTO COVER / SOURCE", 1, total)
    placements.append(_media(page, photos[0][0], fitz.Rect(88, 121, 620, 768), sha=photos[0][1]))
    _text(page, 680, 220, identity["name"], 21, strong=True)
    _box_text(page, fitz.Rect(684, 255, 1110, 530),
              f"LOOK: {look}\nBRAND: {identity.get('brand','TBC')}\n"
              f"SKU: {identity['sku']}\nCOLOUR: {identity.get('colour','TBC')}\n"
              f"REFERENCES: {len(photos)} verified image files\n\n"
              "ORIGINAL ITALIAN ABC PROTOCOL / 18 SECTIONS\n"
              "SIX-PAGE CLARAMAE STRUCTURAL AUTHORITY\n\n"
              "STATUS: CANDIDATE / NOT APPROVED", 13)
    # Claramae 1: four real illustrated views, without blending source photos.
    page = _new(doc, identity, "01 / FOUR-VIEW COUTURE", 2, total)
    _text(page, 55, 112, "FRONT / TRUE SIDE / THREE-QUARTER / BACK", 12, strong=True)
    placements.append(_media(page, four, fitz.Rect(55, 128, 1135, 748)))
    _text(page, 60, 782, "Four-view candidate requires model, garment and source-fidelity review.", 9, color=MUTED)
    # Claramae 2: visual technical artwork; no silhouette-only fake patterns.
    page = _new(doc, identity, "02 / FLATS AND MATERIALS", 3, total)
    placements.append(_media(page, technical, fitz.Rect(62, 122, 1105, 710)))
    _text(page, 60, 767, "Candidate technical master: verify front/back and construction relationships.", 9, color=MUTED)
    # Claramae 3: illustrated construction with known/TBC provenance.
    page = _new(doc, identity, "03 / WORKMANSHIP DETAIL", 4, total)
    placements.append(_media(page, construction, fitz.Rect(62, 120, 1105, 717)))
    _text(page, 60, 767, "Internal layers, seam allowances and measurements: LAB MUST CONFIRM.", 9, color=MUTED)
    # Claramae 4: actual editable concept pattern pieces.
    page = _new(doc, identity, "04 / PATTERNS AND ASSEMBLY", 5, total)
    columns = min(4, len(patterns))
    rows = (len(patterns) + columns - 1) // columns
    if rows > 4:
        raise DossierAssemblyError("Too many concept patterns for single A3 page")
    box_w = 1090 / columns
    box_h = 565 / rows
    for i, file in enumerate(patterns):
        row, col = divmod(i, columns)
        left, top = 52 + col * box_w, 145 + row * box_h
        panel = fitz.Rect(left + 8, top + 22, left + box_w - 12, top + box_h - 12)
        page.draw_rect(fitz.Rect(left, top, left + box_w - 4, top + box_h - 2),
                       width=.5, color=(.79, .79, .79))
        _text(page, left + 8, top + 15, file.stem + " / CONCEPT / NOT TO SCALE", 8)
        placements.append(_media(page, file, panel))
    _text(page, 58, 754, "Editable SVG concepts only. Cutting, grading, fit and physical measurements TBC.", 9, color=MUTED)
    # Claramae 5: actually supplied material and specification register.
    page = _new(doc, identity, "05 / ATELIER REGISTER", 6, total)
    _text(page, 48, 123, "FABRIC / TRIM / COLOUR REGISTER", 14, strong=True)
    _line_rows(page, materials[:15], start_y=140, end_y=575)
    _text(page, 48, 607, "PRODUCT SPECIFICATION / TRACEABLE FACTS", 13, strong=True)
    _line_rows(page, specrows[:5], start_y=625, end_y=791)
    # Claramae 6: all real photographs, never thumbnails substituted.
    for first in range(0, len(photos), 6):
        no = len(doc) + 1
        page = _new(doc, identity, "06 / ORIGINAL SOURCE PHOTOGRAPHS", no, total)
        for j, (source, sha) in enumerate(photos[first:first+6]):
            x, y = 57 + (j % 3)*370, 122 + (j // 3)*330
            placements.append(_media(page, source, fitz.Rect(x, y, x+330, y+292), sha=sha))
            _text(page, x + 3, y + 310, f"{first+j+1:02d} / {source.name[:22]} / {sha[:10]}", 8)
    if len(doc) != total:
        raise DossierAssemblyError(f"Internal PDF page count mismatch: {len(doc)} != {total}")
    output_dir.mkdir(parents=True)
    pdf = output_dir / f"ABC_{_safe(look)}_A3_CANDIDATE_REVIEW.pdf"
    doc.set_metadata({"title":f"ABC {identity['name']} — Candidate review, not approved"})
    doc.save(pdf, garbage=4, deflate=True)
    doc.close()
    with fitz.open(pdf) as check:
        if len(check) != total or any(
            abs(p.rect.width - PAGE_W) > 2 or abs(p.rect.height - PAGE_H) > 2 for p in check
        ):
            raise DossierAssemblyError("Final A3 page integrity check failed")
        if any(not p.get_text().strip() for p in check):
            raise DossierAssemblyError("Empty PDF page detected")
    result = {
        "look_id": look,
        "pdf": pdf.name,
        "pdf_sha256": digest(pdf),
        "pages": total,
        "six_page_roles": list(PAGE_ROLES),
        "photo_count": len(photos),
        "pattern_svg_count": len(patterns),
        "source_originals_verified": True,
        "artwork_and_technical_assets_present": True,
        "visual_fidelity_review": cfg.get("visual_fidelity_review") or "PENDING_OWNER_AND_ATELIER",
        "owner_approval": False,
        "factory_ready": False,
        "release": "CANDIDATE_REVIEW_NOT_APPROVED",
        "placements": placements,
    }
    qc = output_dir / "ABC_DOSSIER_AUDIT.json"
    qc.write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    archive = output_dir / f"ABC_{_safe(look)}_CANDIDATE_REVIEW.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as package:
        package.write(pdf, pdf.name)
        package.write(qc, qc.name)
        package.write(manifest_file, "SOURCE_ASSEMBLY_MANIFEST.json")
        for path in [four, technical, construction, *patterns, *[p for p, _ in photos],
                     _path(base, cfg, "materials_register"),
                     _path(base, cfg, "product_specification")]:
            package.write(path, "assets/" + path.relative_to(base).as_posix())
    with zipfile.ZipFile(archive) as package:
        if package.testzip() is not None:
            raise DossierAssemblyError("ZIP integrity check failed")
    result["zip"] = archive.name
    result["zip_sha256"] = digest(archive)
    return result


def main() -> int:
    p = argparse.ArgumentParser(description="Assemble actual ABC art and source images; never invent missing art")
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    print(json.dumps(build(args.manifest, args.output), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
