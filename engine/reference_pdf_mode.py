"""One PDF ingestion route for one or many product-specific ABC dossiers.

The reference archive PDF defines INPUT STRUCTURE; the separate visual design
reference guides dossier styling; original Italian 18-section PDF controls
mandatory outputs. This module extracts evidence, NOT approved fashion artwork.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path

import fitz
from PIL import Image

EXPECTED_REFERENCE_SHA256 = "973339ab430f23646b6554dff4a4f8f37076f74221eb6c7813df8f9b97a321a7"
MIN_ABS_PAGE_SIZE = 100
MAX_PAGES = 600
ALLOWED_CURRENCIES = r"AED|USD|EUR|GBP|SAR|QAR|KWD|BHD"
SKU_PATTERN = re.compile(r"^[A-Z]{1,6}[A-Z0-9-]{7,28}$")
PRICE_PATTERN = re.compile(r"^(" + ALLOWED_CURRENCIES + r")\s*([\d,]+(?:\.\d{1,2})?)$", re.I)
ARCHIVE_LABEL = re.compile(r"\bPROJECT\s*26\b.*\bARCHIVE\b", re.I)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def classify_page(page: fitz.Page) -> dict:
    raw_lines = [x.strip() for x in page.get_text("text").splitlines() if x.strip()]
    price_index = next((i for i, line in enumerate(raw_lines)
                        if PRICE_PATTERN.fullmatch(line)), None)
    price = PRICE_PATTERN.fullmatch(raw_lines[price_index]) if price_index is not None else None
    head = raw_lines[:price_index] if price_index is not None else raw_lines[:12]
    category_line = next((line for line in head if " / " in line and "PROJECT" not in line.upper()), None)
    category_index = head.index(category_line) if category_line else -1
    archive_format = bool(head and ARCHIVE_LABEL.search(head[0]))
    brand = head[1] if len(head) > 1 and archive_format else "TBC"
    if category_index >= 0:
        title_parts = head[category_index+1:]
    elif archive_format:
        title_parts = head[2:]
    else:
        # A product-only PDF commonly begins with its actual product name,
        # followed by price and SKU. Do not skip that first line.
        title_parts = head[:1]
    if not price:
        title_parts = title_parts[:2]
    name = " ".join(title_parts).strip() or "UNIDENTIFIED — TBC"
    sku = next((x for x in raw_lines[(price_index or 0)+1:]
                if SKU_PATTERN.fullmatch(x) and not x.isdigit()), None)
    if sku:
        sku_index = raw_lines.index(sku, (price_index or 0)+1)
        candidate = raw_lines[sku_index+1] if sku_index+1 < len(raw_lines) else None
        # The next line may be a full description, not a colour variant.
        variant = (candidate if candidate and len(candidate) <= 32
                   and len(candidate.split()) <= 4 and not re.search(r"[.!?]", candidate)
                   else None)
    else:
        variant = None
    return {
        "name": name,
        "brand": brand,
        "category_source": category_line or ("Bra (product title)" if re.search(r"\bbra\b", name, re.I) else "TBC"),
        "sku": sku,
        "variant": variant if variant and not variant.lower().startswith(("official", "project")) else None,
        "currency": price.group(1).upper() if price else None,
        "price": price.group(2).replace(",", "") if price else None,
        "documented_text": page.get_text("text").strip(),
        "source_page": page.number+1,
    }


def _stable_key(record: dict, page: int) -> str:
    # Two pages join one look ONLY when SKU and colour variant are explicit.
    if record["sku"] and record["variant"]:
        return "sku:" + record["sku"].upper() + ":" + record["variant"].casefold()
    return "page:" + str(page)


def _safe_name(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", value)
    return (cleaned.strip("_") or "UNKNOWN")[:64]


def process_pdf(pdf_path: str | Path, output_dir: str | Path, *,
                expected_pdf_sha256: str | None = None) -> dict:
    """Extract actual PDF-embedded photos, one independent record per product.

    No web/network claims, inferred material specs, or synthetic fallback photos.
    The attachment remains read-only; saves only into the selected output folder.
    """
    src = Path(pdf_path).resolve()
    out = Path(output_dir).resolve()
    if not src.is_file() or src.suffix.lower() != ".pdf":
        raise ValueError("A real readable source PDF path is required")
    if src == out or src.is_relative_to(out):
        raise ValueError("Refuse to write over or inside the original source path")
    payload = src.read_bytes()
    digest = sha256_bytes(payload)
    if expected_pdf_sha256 and digest != expected_pdf_sha256:
        raise ValueError("Reference PDF SHA-256 does not match the expected original")
    with fitz.open(stream=payload, filetype="pdf") as pdf:
        if pdf.is_encrypted:
            raise ValueError("Encrypted source PDF requires separately authorized access")
        if not 1 <= len(pdf) <= MAX_PAGES:
            raise ValueError("PDF page count outside supported bounds")
        pages = []
        products = []
        by_key = {}
        for i, page in enumerate(pdf):
            if page.rect.width < MIN_ABS_PAGE_SIZE or page.rect.height < MIN_ABS_PAGE_SIZE:
                raise ValueError(f"Page {i+1} too small to inspect")
            record = classify_page(page)
            key = _stable_key(record, i+1)
            if key not in by_key:
                by_key[key] = len(products)
                products.append({
                    "look_id": f"ABC-SRC-{len(products)+1:03d}",
                    "product_identity": {k:record[k] for k in
                                         ("brand","name","sku","variant","category_source","currency","price")},
                    "page_numbers": [], "original_images": [],
                    "source_evidence_status": "PDF_EMBEDDED_BYTES_VERIFIED",
                    "four_view_status": "NOT_GENERATED",
                    "technical_status": "NOT_GENERATED",
                    "dossier_status": "NOT_GENERATED",
                    "release": "NOT APPROVED",
                })
            product = products[by_key[key]]
            product["page_numbers"].append(i+1)
            images = []
            seen_xref = set()
            masks = {entry[0]: entry[1] for entry in page.get_images(full=True) if entry[1]}
            for item in page.get_image_info(xrefs=True):
                xref = item.get("xref", 0)
                if not xref or xref in seen_xref:
                    continue
                seen_xref.add(xref)
                extracted = pdf.extract_image(xref)
                raw = extracted["image"]
                if not raw:
                    continue
                image_record = {
                    "source_page": i+1, "xref": xref,
                    "width_px": extracted["width"],
                    "height_px": extracted["height"],
                    "sha256": sha256_bytes(raw),
                    "source_kind": "PDF_EMBEDDED_IMAGE_NOT_VERIFIED_WEBSITE_MASTER",
                    "placements": [],
                }
                smask_xref = masks.get(xref)
                if smask_xref:
                    mask_record = pdf.extract_image(smask_xref)
                    mask_raw = mask_record["image"]
                    with Image.open(io.BytesIO(raw)) as base_image, Image.open(io.BytesIO(mask_raw)) as mask_image:
                        rgba = base_image.convert("RGBA")
                        mask = mask_image.convert("L")
                        if mask.size != rgba.size:
                            raise ValueError("PDF soft mask dimensions do not match source image")
                        rgba.putalpha(mask)
                        encoded = io.BytesIO()
                        rgba.save(encoded, format="PNG")
                    image_record["soft_mask_xref"] = smask_xref
                    image_record["soft_mask_sha256"] = sha256_bytes(mask_raw)
                    image_record["soft_mask_extension"] = mask_record.get("ext", "bin").lower()
                    image_record["_mask_content"] = mask_raw
                    image_record["display_sha256"] = sha256_bytes(encoded.getvalue())
                    image_record["_display_content"] = encoded.getvalue()
                    image_record["display_provenance"] = "RECONSTRUCTED_FROM_PDF_IMAGE_AND_SOFT_MASK; ORIGINAL_STREAMS_PRESERVED"
                for rect in page.get_image_rects(xref):
                    image_record["placements"].append([round(float(n),2) for n in rect])
                extension = extracted.get("ext","bin").lower()
                image_record["extension"] = extension
                image_record["_content"] = raw
                images.append(image_record)
            pages.append({
                "page": i+1, "product_key": key,
                "page_size_pt": [round(page.rect.width,2),round(page.rect.height,2)],
                "text": record["documented_text"],
                "image_count": len(images),
            })
            for photo in images:
                # A repeated asset may appear on several PDF pages; keep each page
                # provenance but avoid copying the same binary twice per look.
                if any(p["sha256"] == photo["sha256"] for p in product["original_images"]):
                    continue
                product["original_images"].append(photo)
    # All parsing must succeed before writing. Do not overwrite a prior run.
    if out.exists() and any(out.iterdir()):
        raise FileExistsError("Output directory is not empty; use a versioned destination")
    out.mkdir(parents=True, exist_ok=True)
    for product in products:
        identifier = _safe_name(product["product_identity"].get("sku") or product["look_id"])
        folder = out / f"{product['look_id']}_{identifier}" / "source_photos"
        folder.mkdir(parents=True)
        for i, photo in enumerate(product["original_images"],1):
            name = f"p{photo['source_page']:03d}_{i:03d}_{photo['sha256'][:12]}.{photo['extension']}"
            target = folder / name
            target.write_bytes(photo.pop("_content"))
            photo["relative_path"] = target.relative_to(out).as_posix()
            if sha256_bytes(target.read_bytes()) != photo["sha256"]:
                raise ValueError("Exported source image checksum mismatch")
            if "_mask_content" in photo:
                mask = folder / (target.stem + "_soft_mask." + photo["soft_mask_extension"])
                mask.write_bytes(photo.pop("_mask_content"))
                if sha256_bytes(mask.read_bytes()) != photo["soft_mask_sha256"]:
                    raise ValueError("PDF soft mask checksum mismatch")
                photo["soft_mask_relative_path"] = mask.relative_to(out).as_posix()
                display = folder / (target.stem + "_display_rgba.png")
                display.write_bytes(photo.pop("_display_content"))
                if sha256_bytes(display.read_bytes()) != photo["display_sha256"]:
                    raise ValueError("PDF reconstructed display checksum mismatch")
                photo["display_relative_path"] = display.relative_to(out).as_posix()
    manifest = {
        "schema_version":1, "mode":"ABC_REFERENCE_PDF_MODE",
        "source_pdf_name":src.name, "source_pdf_sha256":digest,
        "matches_fixed_five_page_reference":digest == EXPECTED_REFERENCE_SHA256,
        "pages":pages, "product_count":len(products), "products":products,
        "source_authorities":{
            "archive_input_example":"Five-page Agent Provocateur Archive Reference (input format only)",
            "dossier_structural_reference":"references/approved/ABC_AP01_Claramae_Original_6_Page_A4_Reference.pdf",
            "dossier_structural_reference_sha256":"0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39",
            "dossier_design_language":"Six-page Claramae structure and 53-page AP visual corpus; known omissions in later looks",
            "dossier_requirements":"Original Italian ABC Protocol, 18 sections",
            "product_facts":"Current attached source PDF only",
        },
        "production_note":"One unchanged engine / one protocol / separate dossier per detected look. No artwork, pattern, PDF dossier or approval is claimed by this extractor.",
    }
    (out/"SOURCE_EVIDENCE_MANIFEST.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    with (out/"PRODUCT_INDEX.csv").open("w",newline="",encoding="utf-8") as fh:
        writer=csv.writer(fh)
        writer.writerow(("look_id","source_pages","brand","name","sku","variant","currency","price","image_count","release"))
        for product in products:
            item=product["product_identity"]
            writer.writerow((product["look_id"],";".join(map(str,product["page_numbers"])),
                             item["brand"],item["name"],item["sku"],item["variant"],
                             item["currency"],item["price"],len(product["original_images"]),"NOT APPROVED"))
    return manifest


def main() -> None:
    p=argparse.ArgumentParser(description="ABC reference PDF — product-by-product evidence extraction")
    p.add_argument("--source",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--expect-sha256")
    args=p.parse_args()
    manifest=process_pdf(args.source,args.output,expected_pdf_sha256=args.expect_sha256)
    print(json.dumps({"status":"SOURCE_EXTRACTED_NOT_DOSSIER","products":manifest["product_count"],
                      "pages":len(manifest["pages"]),
                      "images":sum(len(item["original_images"]) for item in manifest["products"]),
                      "manifest":str(args.output/"SOURCE_EVIDENCE_MANIFEST.json")},indent=2))


if __name__=="__main__":
    main()
