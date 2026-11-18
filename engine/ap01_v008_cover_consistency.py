"""AP-01 v008: source-preserving cover/index consistency repair.

No new garment illustration is claimed. v004-v007 and locked art remain intact.
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from collections import Counter
from pathlib import Path

import fitz
from PIL import Image,ImageDraw

from engine.ap01_v007_page_number_repair import PDF_NAME as V007_NAME
from engine.ap01_v007_page_number_repair import image_digests
from engine.ap01_v006_semantic_review import _sha

PDF_NAME="ABC_AP01_v008_CONSISTENT_16_PAGE_REVIEW_NOT_APPROVED.pdf"
TITLE_INDEX={
    11:"SOURCE VIEW ATLAS",
    12:"OBSERVED GARMENT / EVIDENCE",
    13:"MATERIAL / COMPONENT REGISTER",
    14:"ITALIAN ABC / 18-SECTION TRACE",
    15:"RELEASE / QUALITY DECISION",
    16:"SIDE-VIEW / GEOMETRY GATE",
}


def _replace_exact(page, original, replacement):
    hits=page.search_for(original)
    if len(hits)!=1:
        raise ValueError(f"Cover phrase missing or ambiguous: {original} ({len(hits)})")
    box=hits[0]
    page.add_redact_annot(fitz.Rect(box.x0-1,box.y0-1,box.x1+1,box.y1+1),
                          fill=(1,1,1))
    page.apply_redactions(images=0,graphics=0)
    page.insert_text((box.x0,box.y1-2),replacement,
                     fontsize=11,fontname="helv",color=(0.12,0.16,0.22))
    if page.search_for(original):
        raise ValueError(f"Old cover label remains: {original}")
    if not page.search_for(replacement):
        raise ValueError(f"New cover label not searchable: {replacement}")


def _update_cover(page):
    _replace_exact(page,"EXPERIMENTAL REBUILD v004","SOURCE REVIEW v008 / NOT APPROVED")
    _replace_exact(page,"1 look / 10 landscape pages","1 look / 16 A3 landscape pages")
    for number, heading in TITLE_INDEX.items():
        # Existing v004 cover index: x=500, PDF-from-bottom y=H-365-(n-2)*29.
        # PyMuPDF uses top-origin, so insertion baseline is 365+(n-2)*29.
        y=365+(number-2)*29
        label=f"{number}. {heading}"
        page.insert_text((500,y),label,fontsize=9,fontname="helv",
                         color=(0.12,0.16,0.22))
        page.insert_link({
            "kind":fitz.LINK_GOTO,
            "from":fitz.Rect(493,y-13,1030,y+5),
            "page":number-1,
        })
        if not page.search_for(label):
            raise ValueError(f"Cover navigation label missing: {label}")


def _render(doc, folder):
    for n in (1,11,16):
        pix=doc[n-1].get_pixmap(matrix=fitz.Matrix(.8,.8),alpha=False)
        pix.save(folder/f"ABC_AP01_v008_page_{n:02d}.png")
    thumbs=[]
    for p in doc:
        pix=p.get_pixmap(matrix=fitz.Matrix(.28,.28),alpha=False)
        thumbs.append(Image.frombytes("RGB",(pix.width,pix.height),pix.samples))
    w,h=thumbs[0].size
    canvas=Image.new("RGB",(4*w,4*(h+25)),(239,239,238))
    draw=ImageDraw.Draw(canvas)
    for i,img in enumerate(thumbs):
        x=i%4*w
        y=i//4*(h+25)
        canvas.paste(img,(x,y+20))
        draw.text((x+5,y+4),f"PAGE {i+1:02d}",fill=(24,24,24))
    canvas.save(folder/"ABC_AP01_v008_ALL_16_PAGES.png",optimize=True)


def _zip_package(folder):
    folder=Path(folder)
    dest=folder/"ABC_AP01_v008_Review_Package.zip"
    items=[
        PDF_NAME,"ABC_AP01_v008_QC_REPORT.json",
        "ABC_AP01_v008_ALL_16_PAGES.png",
        "ABC_AP01_v008_page_01.png",
        "ABC_AP01_v008_page_11.png",
        "ABC_AP01_v008_page_16.png",
        "README_BN.txt",
    ]
    with zipfile.ZipFile(dest,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
        for name in items:
            target=folder/name
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=(0o644 << 16)
            out.writestr(info,target.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    return dest


def build(v007_folder: Path, output_folder: Path):
    v007_folder=Path(v007_folder)
    output_folder=Path(output_folder)
    output_folder.mkdir(parents=True,exist_ok=True)
    prior_pdf=v007_folder/V007_NAME
    prior=json.loads((v007_folder/"ABC_AP01_v007_QC_REPORT.json").read_text())
    if prior["output_sha256"]!=_sha(prior_pdf):
        raise ValueError("v007 immutable source checksum mismatch")
    pdf=output_folder/PDF_NAME
    if pdf.exists():
        raise FileExistsError("Refuse overwrite of existing v008")
    with fitz.open(prior_pdf) as src,fitz.open() as dst:
        if len(src)!=16:
            raise ValueError("Input not 16 pages")
        old_images=image_digests(src)
        dst.insert_pdf(src)
        _update_cover(dst[0])
        dst.set_metadata({
            "title":"ABC AP01 v008 / 16-Page Evidence Review / NOT APPROVED",
            "subject":"16-page cover and index consistency; source illustration fidelity still blocked",
        })
        dst.save(pdf,garbage=3,deflate=True)
    with fitz.open(pdf) as doc:
        if image_digests(doc)!=old_images:
            raise ValueError("Reference image bytes changed")
        cover=doc[0].get_text()
        for text in ("SOURCE REVIEW v008 / NOT APPROVED",
                     "1 look / 16 A3 landscape pages"):
            if text not in cover:raise ValueError(f"New cover text missing: {text}")
        for old in ("EXPERIMENTAL REBUILD v004","1 look / 10 landscape pages"):
            if old in cover:raise ValueError(f"Stale cover text remains: {old}")
        for number,heading in TITLE_INDEX.items():
            if f"{number}. {heading}" not in cover:
                raise ValueError(f"Missing cover entry {number}")
        links=doc[0].get_links()
        for number in TITLE_INDEX:
            if not any(l.get("kind")==fitz.LINK_GOTO and l.get("page")==number-1
                       for l in links):
                raise ValueError(f"Cover link to page {number} missing")
        for number,page in enumerate(doc,1):
            if not page.search_for(f"{number} / 16"):
                raise ValueError(f"Page numbering wrong on page {number}")
            if abs(page.rect.width-1190.55)>3 or abs(page.rect.height-841.89)>3:
                raise ValueError(f"Non-A3 page: {number}")
        if doc[10].search_for("TRUE SIDE / WORN"):
            raise ValueError("Incorrect view label regressed")
        if not doc[10].search_for("SIDE ANGLE / WORN"):
            raise ValueError("Correct view label disappeared")
        _render(doc,output_folder)

    report={
        "status":"STRUCTURAL_REVIEW_PASS / COUTURE_NOT_APPROVED",
        "pdf":PDF_NAME,
        "pdf_sha256":_sha(pdf),
        "source_version":"v007",
        "source_sha256":_sha(prior_pdf),
        "pages":16,
        "page_numbers_verified":16,
        "cover_page_count_matches_pdf":True,
        "index_pages_11_to_16_linked":True,
        "embedded_source_images_sha256_unchanged":True,
        "side_angle_photo_correctly_labeled":True,
        "four_view_couture_illustration_verified":False,
        "factory_pattern_ready":False,
        "protocol_status_counts":prior["protocol_section_counts"],
        "final_release":"BLOCKED / NOT APPROVED / USER REVIEW PENDING",
    }
    (output_folder/"ABC_AP01_v008_QC_REPORT.json").write_text(
        json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf8"
    )
    (output_folder/"README_BN.txt").write_text(
        "ABC Couture Engine - AP-01 v008 Review\n\n"
        "এই ফাইলে ১৬ পৃষ্ঠার A3 PDF, পৃষ্ঠা-প্রিভিউ এবং যাচাই রিপোর্ট আছে।\n"
        "পৃষ্ঠা নম্বর, সূচি এবং Side-Angle ছবির ভুল লেবেল ঠিক করা হয়েছে।\n"
        "আগের Original Photograph/Artwork অপরিবর্তিত।\n"
        "নতুন চার-ভিউ Couture Illustration তৈরি বা অনুমোদিত হয়নি।\n"
        "Pattern ও গার্মেন্টের অজানা মাপ LAB MUST CONFIRM।\n"
        "এটি Experimental Review, Final বা Production-Ready নয়।\n",
        encoding="utf8"
    )
    archive=_zip_package(output_folder)
    report["package_name"]=archive.name
    report["package_sha256"]=_sha(archive)
    return report


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--source-dir",default="v007_outputs")
    parser.add_argument("--output-dir",default="v008_outputs")
    args=parser.parse_args()
    print(json.dumps(build(Path(args.source_dir),Path(args.output_dir)),indent=2))
