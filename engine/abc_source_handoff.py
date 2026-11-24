"""A3 evidence-review handoff for the EXISTING ABC Couture Engine.

Consumes engine.reference_pdf_mode.process_pdf instead of creating a new
extractor/protocol. This produces useful source-backed review pages and a ZIP,
but NEVER claims the required four-view artwork or technical drawings exist.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import zipfile
from pathlib import Path

import fitz
from PIL import Image

from .reference_pdf_mode import process_pdf

A3 = (1190.55, 841.89)
PROTOCOL_SHA = "ecfa09248b1a90356d8e48c1c1e93df8cfd6ea2bff700806e98663c4af28d9f4"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe_text(value: object) -> str:
    return str(value or "TBC").encode("latin-1", errors="replace").decode("latin-1")


def label(page: fitz.Page, title: str, look: str) -> None:
    page.insert_text((38, 42), "ABC COUTURE / SOURCE EVIDENCE REVIEW", fontsize=15, fontname="hebo")
    page.draw_line((38, 53), (1152, 53), color=(.5, .5, .5), width=.6)
    page.insert_text((38, 78), safe_text(title)[:105], fontsize=12)
    page.insert_text((38, 809),
                     "REVIEW ONLY - NO AUTOMATIC COUTURE / FACTORY APPROVAL",
                     fontsize=9, color=(.4, .4, .4))
    page.insert_text((1050, 809), look[:16], fontsize=9)


def textbox(page: fitz.Page, rect: fitz.Rect, value: str, size=10) -> None:
    if page.insert_textbox(rect, safe_text(value), fontsize=size,
                           lineheight=1.2) < 0:
        raise ValueError("TEXT_OVERFLOW: source text cannot be silently clipped")


def source_image(page: fitz.Page, root: Path, asset: dict, rect: fitz.Rect) -> None:
    path = (root / asset["relative_path"]).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError("SOURCE_IMAGE_MISSING_OR_UNSAFE")
    if digest(path) != asset["sha256"]:
        raise ValueError("SOURCE_IMAGE_CHECKSUM_MISMATCH")
    with Image.open(path) as image:
        image.verify()
    display = path
    if asset.get("display_relative_path"):
        candidate = (root / asset["display_relative_path"]).resolve()
        if not candidate.is_relative_to(root.resolve()) or not candidate.is_file():
            raise ValueError("SOURCE_DISPLAY_IMAGE_MISSING_OR_UNSAFE")
        if digest(candidate) != asset.get("display_sha256"):
            raise ValueError("SOURCE_DISPLAY_IMAGE_CHECKSUM_MISMATCH")
        with Image.open(candidate) as image:
            image.verify()
        display = candidate
    page.draw_rect(rect, color=(.7, .7, .7), width=.6)
    page.insert_image(rect, filename=str(display), keep_proportion=True)


def make_pdf(manifest: dict, evidence: Path, target: Path) -> int:
    doc = fitz.open()
    products = manifest["products"]
    cover = doc.new_page(width=A3[0], height=A3[1])
    label(cover, f"{len(products)} independently extracted source looks", "COVER")
    textbox(cover, fitz.Rect(55, 120, 630, 220),
            "ORIGINAL ITALIAN ABC PROTOCOL / 18 SECTIONS\nSOURCE PRESERVED. RELEASE NOT APPROVED.", 17)
    lines = "\n".join(
        f"{p['look_id']} - {p['product_identity'].get('name') or 'TBC'} "
        f"({len(p['original_images'])} photographs)"
        for p in products
    )
    textbox(cover, fitz.Rect(55, 270, 620, 680), "LOOK INDEX\n" + lines, 12)
    if products and products[0]["original_images"]:
        source_image(cover, evidence, products[0]["original_images"][0],
                     fitz.Rect(710, 110, 1120, 740))

    for idx, product in enumerate(products, 1):
        title = product["product_identity"].get("name") or "Unidentified garment"
        ident = product["product_identity"]
        p = doc.new_page(width=A3[0], height=A3[1])
        label(p, title + " / Four-view couture illustration", f"{idx} / 01")
        for n, view in enumerate(("FRONT", "TRUE SIDE / PROFILE", "THREE-QUARTER", "BACK")):
            rect = fitz.Rect(40 + n*282, 115, 306 + n*282, 733)
            p.draw_rect(rect, color=(.5, .5, .5), width=.6)
            textbox(p, fitz.Rect(rect.x0+13, 135, rect.x1-12, 180), view, 11)
            textbox(p, fitz.Rect(rect.x0+13, 260, rect.x1-12, 390),
                    "NOT GENERATED / NOT VERIFIED.\nNo source photo may be passed off as couture artwork.", 10)

        p = doc.new_page(width=A3[0], height=A3[1])
        label(p, title + " / Technical, patterns and materials", f"{idx} / 02")
        for n, heading in enumerate(("FRONT TECHNICAL FLAT", "BACK TECHNICAL FLAT",
                                     "PATTERN / CUTTING STUDY")):
            rect = fitz.Rect(40+n*375, 115, 395+n*375, 560)
            p.draw_rect(rect, color=(.5, .5, .5), width=.6)
            textbox(p, fitz.Rect(rect.x0+13, 134, rect.x1-13, 184), heading, 11)
            textbox(p, fitz.Rect(rect.x0+13, 264, rect.x1-13, 385),
                    "UNSEEN / TBC - garment evidence and lab measurements required.", 10)
        textbox(p, fitz.Rect(50, 595, 1130, 757),
                f"SKU: {ident.get('sku') or 'TBC'}\n"
                f"COLOUR: {ident.get('variant') or 'TBC'}\n"
                "NOT TO SCALE / NON IN SCALA. Composition, Pantone, stretch, "
                "seams, sizing and fit: LAB MUST CONFIRM.", 11)

        p = doc.new_page(width=A3[0], height=A3[1])
        label(p, title + " / Construction evidence and limitations", f"{idx} / 03")
        textbox(p, fitz.Rect(50, 125, 1120, 330),
                "EVIDENCE STATUS: PDF-embedded original image bytes retained and hashed.\n\n"
                "OBSERVED: only visual features actually supported by source imagery.\n"
                "INFERRED / TBC: any plausible but unseen construction details.\n"
                "PROPOSED / TBC: potential sample-making methods, not confirmed facts.\n"
                "LAB MUST CONFIRM: measurements, composition, closures and fit.", 12)
        textbox(p, fitz.Rect(50, 375, 1120, 690),
                "RELEASE BLOCKERS\n\n"
                "1. Genuine four-view couture fashion illustration has not been generated.\n"
                "2. Technical flats, pattern pieces and cutting plan are not verified.\n"
                "3. Physical measurement, fabric and workmanship verification is absent.\n"
                "4. Complete Italian ABC 18-section final fidelity review is pending.\n"
                "No details are invented to remove these blockers.", 12)

        images = product["original_images"]
        for first in range(0, len(images), 6):
            p = doc.new_page(width=A3[0], height=A3[1])
            label(p, title + " / Original source photographs", f"{idx} / 04")
            for j, item in enumerate(images[first:first+6]):
                col, row = j%3, j//3
                x, y = 44 + col*375, 104 + row*333
                source_image(p, evidence, item, fitz.Rect(x, y, x+335, y+285))
                textbox(p, fitz.Rect(x, y+290, x+335, y+322),
                        f"{first+j+1:02d} | {item['width_px']}x{item['height_px']} px | "
                        f"SHA {item['sha256'][:12]}", 8)

    target.parent.mkdir(parents=True, exist_ok=True)
    doc.set_metadata({"title":"ABC source evidence review - NOT APPROVED"})
    total=len(doc)
    doc.save(target, garbage=4, deflate=True)
    doc.close()
    with fitz.open(target) as verify:
        if len(verify)!=total or any(abs(page.rect.width-A3[0])>2 for page in verify):
            raise ValueError("A3 PDF validation failed")
    return total


def run(source: Path, output: Path, *, root: Path | None = None,
        expected_source_sha256: str | None = None) -> dict:
    root = (root or Path(__file__).resolve().parents[1]).resolve()
    source, output = Path(source).resolve(), Path(output).resolve()
    protocol = root/"protocol/source/ABC_Protocol_original.pdf"
    if not protocol.is_file() or digest(protocol) != PROTOCOL_SHA:
        raise ValueError("Unchanged original Italian ABC Protocol is mandatory")
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("Output not empty; previous work must not be overwritten")
    if source.suffix.lower() != ".pdf" or not source.is_file() or source.is_relative_to(output):
        raise ValueError("A distinct, existing PDF source is mandatory")
    output.mkdir(parents=True, exist_ok=True)
    evidence=output/"evidence"
    manifest=process_pdf(source, evidence,
                         expected_pdf_sha256=expected_source_sha256)
    products=manifest["products"]
    if not products or any(not p["original_images"] for p in products):
        raise ValueError("Each look requires actual source photographs")
    pdf=output/"ABC_Source_Review_NOT_APPROVED.pdf"
    count=make_pdf(manifest,evidence,pdf)
    qc={
        "source_sha256": digest(source), "protocol_sha256":digest(protocol),
        "looks":len(products), "pdf_pages":count,
        "original_pdf_embedded_photos":sum(len(p["original_images"]) for p in products),
        "four_view":"NOT_GENERATED", "technical_patterns":"NOT_VERIFIED",
        "final_release":"BLOCKED / NOT APPROVED"
    }
    (output/"ABC_Source_QC.json").write_text(json.dumps(qc,indent=2)+"\n",encoding="utf-8")
    archive=output/"ABC_Source_Review_NOT_APPROVED.zip"
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,allowZip64=True) as z:
        for f in (pdf,output/"ABC_Source_QC.json",*evidence.rglob("*")):
            if f.is_file():
                z.write(f,f.relative_to(output).as_posix())
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError("ZIP integrity failure")
    qc["zip_sha256"]=digest(archive)
    return qc


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",required=True,type=Path)
    ap.add_argument("--output",required=True,type=Path)
    a=ap.parse_args()
    print(json.dumps(run(a.source,a.output),indent=2))


if __name__=="__main__":
    main()
