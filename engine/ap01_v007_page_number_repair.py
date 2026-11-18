"""Normalize page counters for an immutable 16-page AP-01 v007 review edition.

Corrects the v004/v005 denominator carry-over (/10 and /15). Does not change
source images, artwork locks, garment geometry or the original v004/v005/v006.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

from engine.ap01_v006_semantic_review import PDF_NAME as V006_NAME
from engine.ap01_v006_semantic_review import _sha

PDF_NAME = "ABC_AP01_v007_PAGE_NUMBERED_REVIEW_NOT_APPROVED.pdf"


def image_digests(doc):
    """SHA-256 every embedded raster on each page, including repeated images."""
    digests=[]
    for page in doc:
        hashes=[]
        for rec in page.get_images(full=True):
            xref=rec[0]
            b=doc.extract_image(xref)["image"]
            hashes.append(hashlib.sha256(b).hexdigest())
        digests.append(Counter(hashes))
    return digests


def fix_page_number(page, index: int):
    """Change only the original source page counter to /16.

    Reject missing or ambiguous matches instead of painting over a random region.
    """
    if index == 16:
        if len(page.search_for("16 / 16")) != 1:
            raise ValueError("Last-page counter 16 / 16 missing or ambiguous")
        return
    denominator = 10 if index <= 10 else 15
    old=f"{index} / {denominator}"
    matches=page.search_for(old)
    if len(matches)!=1:
        raise ValueError(f"Missing or ambiguous old page counter: {old}, found={len(matches)}")
    rect=matches[0]
    # Never redact any source image or vector drawing.
    page.add_redact_annot(fitz.Rect(rect.x0-1,rect.y0-.6,rect.x1+1,rect.y1+.6),
                          fill=(1,1,1))
    page.apply_redactions(images=0,graphics=0)
    page.insert_text((rect.x0,rect.y1-2),f"{index} / 16",
                     fontsize=8 if index<=10 else 9,
                     fontname="hebo" if index>10 else "helv",
                     color=(0.12,0.16,0.22))
    if page.search_for(old):
        raise ValueError(f"Stale page counter survives: {old}")
    if len(page.search_for(f"{index} / 16"))!=1:
        raise ValueError(f"Corrected page counter unavailable: {index} / 16")


def build_v007(v006_folder: Path, dest_folder: Path):
    v006_folder=Path(v006_folder)
    dest_folder=Path(dest_folder)
    dest_folder.mkdir(parents=True,exist_ok=True)
    incoming=v006_folder/V006_NAME
    v006_audit=json.loads((v006_folder/"ABC_AP01_v006_SEMANTIC_QC.json").read_text())
    if _sha(incoming)!=v006_audit["pdf_sha256"]:
        raise ValueError("v006 PDF checksum mismatch; refuse to repair altered source")
    outgoing=dest_folder/PDF_NAME
    if outgoing.exists():
        raise FileExistsError("Refuse overwrite of published v007 dossier")

    with fitz.open(incoming) as original,fitz.open() as doc:
        if len(original)!=16:
            raise ValueError("Expected 16-page prior review")
        source_image_digests=image_digests(original)
        doc.insert_pdf(original)
        for n,page in enumerate(doc,start=1):
            fix_page_number(page,n)
        doc.set_metadata({
            "title":"ABC AP-01 v007 / Normalized 16 Page Review / NOT APPROVED",
            "subject":"Illustration, pattern and atelier approval remain blocked"
        })
        doc.save(outgoing,garbage=3,deflate=True)

    with fitz.open(outgoing) as updated:
        if len(updated)!=16:
            raise ValueError("PDF page count changed unexpectedly")
        new_image_digests=image_digests(updated)
        if source_image_digests!=new_image_digests:
            raise ValueError("Reference images changed during page-counter correction")
        for n,page in enumerate(updated,start=1):
            if len(page.search_for(f"{n} / 16"))!=1:
                raise ValueError(f"Counter not readable on page {n}")
            if abs(page.rect.width-1190.55)>3 or abs(page.rect.height-841.89)>3:
                raise ValueError(f"Wrong A3 dimensions on page {n}")
        thumbs=[]
        for p in updated:
            pix=p.get_pixmap(matrix=fitz.Matrix(.28,.28),alpha=False)
            thumbs.append(Image.frombytes("RGB",(pix.width,pix.height),pix.samples))
        for n in (1,11,16):
            page=updated[n-1]
            pix=page.get_pixmap(matrix=fitz.Matrix(.8,.8),alpha=False)
            pix.save(dest_folder/f"ABC_AP01_v007_page_{n:02d}.png")

    w,h=thumbs[0].size
    sheet=Image.new("RGB",(4*w,4*(h+25)),(240,239,238))
    draw=ImageDraw.Draw(sheet)
    for i,thumbnail in enumerate(thumbs):
        x=(i%4)*w
        y=(i//4)*(h+25)
        sheet.paste(thumbnail,(x,y+21))
        draw.text((x+8,y+4),f"PAGE {i+1:02d}",fill=(35,35,35))
    sheet.save(dest_folder/"ABC_AP01_v007_ALL_16_PAGES.png",optimize=True)

    report={
        "status":"PARTIAL / NOT APPROVED",
        "source_version":"v006",
        "input_sha256":_sha(incoming),
        "output_sha256":_sha(outgoing),
        "total_pages":16,
        "page_numbering_consistent":True,
        "page_counters_updated":15,
        "embedded_images_preserved_sha256":True,
        "corrected_source_view":"SIDE ANGLE / WORN",
        "true_orthographic_illustration_verified":False,
        "production_ready":False,
        "protocol_section_counts":v006_audit["protocol_status_counts"],
        "decision":"BLOCKED / USER VISUAL APPROVAL AND ATELIER DATA PENDING"
    }
    (dest_folder/"ABC_AP01_v007_QC_REPORT.json").write_text(
        json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf8"
    )
    return report


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--source-dir",default="v006_outputs")
    parser.add_argument("--output-dir",default="v007_outputs")
    args=parser.parse_args()
    report=build_v007(Path(args.source_dir),Path(args.output_dir))
    print(json.dumps(report,indent=2))
