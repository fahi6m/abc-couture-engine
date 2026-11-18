"""Immutable AP-01 v004 -> v005 *review* dossier: source-linked QC annex.

No garment artwork is generated or replaced here; v004 source PDF stays unchanged.
The output is an evidence review trial, not an atelier-ready dossier.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageFont

from engine.ap01_evidence_recovery import ROOT, V4, OUTPUT, build_manifests, PAGE_TYPES
from engine.quality_gate_experimental import audit_dossier, write_audit

SPEC = ROOT / "protocol/protocol_spec.json"
OUT = Path("trial_delivery")
PDF_NAME = "ABC_AP01_Claramae_v005_REVIEW_NOT_APPROVED.pdf"

# Section statuses are deliberately conservative and do not claim lab evidence.
# Keys map to the *actual* Italian 18-section source protocol.
SECTIONS = {
    1: ("PASS", "AP-01 look identity and original source provenance recorded."),
    2: ("PASS", "Ten existing A3 boards plus four review annex pages."),
    3: ("PASS", "Existing v004 order retained; annex comes after originals."),
    4: ("PASS", "Original photograph and experimental cover remain."),
    5: ("BLOCKED", "v003 illustration reused; generated four-view accuracy unverified."),
    6: ("PARTIAL", "Vector flats/pattern studies are schematic, not factory patterns."),
    7: ("PARTIAL", "Construction studies; internal joins and stitches lab TBC."),
    8: ("PASS", "Five SHA-verified original photographs in source record."),
    9: ("PASS", "Additional A3 technical, component, QC and annex boards."),
    10: ("PARTIAL", "Observed source elements; garment-to-art fidelity not signed off."),
    11: ("BLOCKED", "Locked couture style comparison and model fidelity pending."),
    12: ("PARTIAL", "Sheer tulle/mesh indicated; real layer composition lab TBC."),
    13: ("PARTIAL", "Lace, embroidery and motifs shown; repeat/attachment TBC."),
    14: ("PARTIAL", "Styling footwear not garment evidence; accessories separated."),
    15: ("PARTIAL", "Stable F/T/H/S codes; fibre, Pantone and properties TBC."),
    16: ("BLOCKED", "Measurements, grading and hidden construction absent."),
    17: ("PARTIAL", "A3 rendered; several original photo placements below 300 PPI."),
    18: ("BLOCKED", "No human visual acceptance or atelier sign-off."),
}
GOLD = (139/255, 116/255, 84/255)
INK = (37/255, 39/255, 42/255)


def _txt(page, x, y, text, size=11, font="helv", color=INK):
    page.insert_text((x, y), str(text), fontsize=size, fontname=font, color=color)


def _header(page, code, title, sub):
    w = page.rect.width
    page.draw_rect(fitz.Rect(0, 0, w, 82), fill=(0.965, 0.957, 0.94), color=None)
    _txt(page, 34, 28, "ABC COUTURE  /  SOURCE-CONSTRAINED EVIDENCE TRIAL", 11, "hebo")
    _txt(page, 34, 56, title, 23, "hebo")
    _txt(page, w - 220, 30, code, 10)
    _txt(page, 35, 105, sub, 11)
    page.draw_line((34, 117), (w-34, 117), color=GOLD, width=1.2)


def _panel(page, bounds, heading, note):
    page.draw_rect(bounds, color=(0.8, 0.79, 0.77), width=0.8)
    x0, y0, x1, y1 = tuple(bounds)
    _txt(page, x0+12, y0+22, heading, 15, "hebo")
    _txt(page, x0+12, y1-15, note, 9)


def _photo_sheet(doc, photos, sha_sources):
    page = doc.new_page(width=1190.55, height=841.89)
    _header(page, "ANNEX A / SOURCE PROVENANCE", "FOUR-VIEW SOURCE COVERAGE",
            "Observed source viewpoints do not independently certify correct four-view artwork.")
    cells = [
        ("FRONT / PRODUCT", "photo_02_product_front.png", "OBSERVED / garment-only"),
        ("THREE-QUARTER / MODEL", "photo_03_model_threequarter.png", "OBSERVED / source photo"),
        ("SIDE-ANGLE / MODEL", "photo_04_model_side.png", "NOT A VERIFIED ORTHOGRAPHIC TRUE SIDE"),
        ("BACK / PRODUCT", "photo_05_product_back.png", "OBSERVED / garment-only"),
    ]
    W, H = 545, 300
    for i, (heading, filename, note) in enumerate(cells):
        x = 34+(i%2)*576
        y = 140+(i//2)*330
        rect = fitz.Rect(x, y, x+W, y+H)
        _panel(page, rect, heading, note)
        image_path = V4 / "reference_original" / filename
        actual = hashlib.sha256(image_path.read_bytes()).hexdigest()
        if actual != sha_sources[filename]:
            raise ValueError(f"Original photograph checksum mismatch: {filename}")
        bounds = fitz.Rect(x+20, y+38, x+W-20, y+H-34)
        page.insert_image(bounds, filename=str(image_path), keep_proportion=True)
    return page


def _protocol_sheet(doc, sections, first, last):
    page = doc.new_page(width=1190.55, height=841.89)
    _header(page, f"ANNEX {'B' if first==1 else 'C'} / PROTOCOL",
            f"ITALIAN ABC PROTOCOL / SECTIONS {first:02d}-{last:02d}",
            "Statuses are evidence assessments; PASS does not mean final product approval.")
    _txt(page, 36, 146, "N.", 10, "hebo")
    _txt(page, 95, 146, "AUTHORITATIVE ITALIAN SECTION", 10, "hebo")
    _txt(page, 700, 146, "GATE", 10, "hebo")
    _txt(page, 810, 146, "EVIDENCE / REMAINING WORK", 10, "hebo")
    row_top=158
    for i, n in enumerate(range(first,last+1)):
        y = row_top + i*69
        page.draw_rect(fitz.Rect(34,y,1158,y+65),
                       color=(0.85,0.84,0.81), fill=(1,1,1) if i%2 else (0.97,0.965,0.95),
                       width=0.5)
        status,note=SECTIONS[n]
        _txt(page,46,y+27,f"{n:02d}",15,"hebo")
        raw = sections[n-1]["title_it"]
        # Italian headings may be long; use text box with failure detection.
        area=fitz.Rect(92,y+11,690,y+56)
        available=page.insert_textbox(area,raw,fontsize=12,fontname="hebo",
                                      color=INK,align=0)
        if available<0:
            raise ValueError(f"Section heading does not fit at {n}")
        _txt(page,702,y+27,status,11,"hebo")
        box=fitz.Rect(807,y+8,1150,y+60)
        remaining=page.insert_textbox(box,note,fontsize=10,fontname="helv",color=INK)
        if remaining<0:
            raise ValueError(f"Section note does not fit at {n}")
    return page


def _decision_sheet(doc, original_audit, status_counts, ppi_low):
    page=doc.new_page(width=1190.55,height=841.89)
    _header(page,"ANNEX D / RELEASE GATE","REVIEW & RELEASE DECISION",
            "Immutable v004 evidence carried forward; no new four-view illustration claimed.")
    items=[
        ("SOURCE CHECKSUMS","5 / 5 original photographs verified"),
        ("DOCUMENT STRUCTURE","Original 10 A3 pages preserved; review annexes appended"),
        ("STRUCTURAL EVIDENCE",original_audit["protocol_completeness"]),
        ("ABC SECTIONS",f"{status_counts['PASS']} PASS / {status_counts['PARTIAL']} PARTIAL / {status_counts['BLOCKED']} BLOCKED"),
        ("FOUR-VIEW ILLUSTRATION","NOT VERIFIED - prior v003 art reused in v004"),
        ("PHOTOGRAPH RESOLUTION",f"{ppi_low} v004 photo placements below 300 effective PPI"),
        ("HIDDEN CONSTRUCTION","LAB MUST CONFIRM: measurements, stitch lines, seam allowance"),
        ("USER VISUAL APPROVAL","PENDING - never implied by automated tests"),
    ]
    for i,(left,right) in enumerate(items):
        y=166+i*59
        page.draw_line((42,y+28),(1142,y+28),color=(0.84,0.82,0.79),width=.6)
        _txt(page,44,y,left,11,"hebo")
        _txt(page,370,y,right,12)
    page.draw_rect(fitz.Rect(42,677,1145,779),fill=(0.965,0.957,0.94),
                   color=(0.65,0.58,0.49),width=1)
    _txt(page,59,710,"RELEASE GATE: BLOCKED / NOT APPROVED",20,"hebo")
    _txt(page,59,739,"Independent garment-to-art review and missing atelier evidence remain required.",12)
    return page


def build_v005(directory: Path) -> dict:
    directory=Path(directory)
    directory.mkdir(parents=True,exist_ok=True)
    evidence=build_manifests(directory/"manifests")
    spec=json.loads(SPEC.read_text(encoding="utf-8"))
    assert len(spec["sections"])==18 and [s["id"] for s in spec["sections"]]==list(range(1,19))
    source=json.loads((V4/"output/SOURCE_EVIDENCE_MANIFEST_v004.json").read_text(encoding="utf-8"))
    sha_sources={Path(a["file"]).name:a["sha256"] for a in source["source_photographs"]}
    placement=json.loads((V4/"output/HIGH_DEFINITION_AUDIT_v004.json").read_text(encoding="utf-8"))
    if hashlib.sha256(OUTPUT.read_bytes()).hexdigest()!=placement["pdf_sha256"]:
        raise ValueError("v004 PDF changed since locked high-definition audit")
    low=sum(p["effective_ppi"]<300 for p in placement["placements"] if "reference_original/" in p["asset"])
    counts={s:sum(1 for value,_ in SECTIONS.values() if value==s) for s in ("PASS","PARTIAL","BLOCKED")}
    pdf=directory/PDF_NAME
    if pdf.exists(): raise FileExistsError(f"Refusing overwrite of review artifact: {pdf}")
    with fitz.open(OUTPUT) as old, fitz.open() as doc:
        if len(old)!=10: raise ValueError("Expected 10-page immutable v004 trial")
        doc.insert_pdf(old)
        _photo_sheet(doc,None,sha_sources)
        _protocol_sheet(doc,spec["sections"],1,9)
        _protocol_sheet(doc,spec["sections"],10,18)
        _decision_sheet(doc,evidence,counts,low)
        doc.set_metadata({"title":"ABC Couture / AP-01 Claramae / v005 REVIEW NOT APPROVED",
                          "subject":"Source-linked 18-section assessment / not for production"})
        doc.save(pdf,garbage=3,deflate=True)
    page_manifest=json.loads((directory/"manifests/AP01_v004_page_manifest.json").read_text())
    page_manifest += [
        {"page":11,"type":"original_references","look_id":"ABC-AP-01"},
        {"page":12,"type":"supplementary_pages","look_id":"ABC-AP-01"},
        {"page":13,"type":"supplementary_pages","look_id":"ABC-AP-01"},
        {"page":14,"type":"supplementary_pages","look_id":"ABC-AP-01"},
    ]
    views=json.loads((directory/"manifests/AP01_v004_view_manifest.json").read_text())
    result=audit_dossier(pdf,look_count=1,page_manifest=page_manifest,view_manifest=views)
    if result["issues"] or result["pages"]!=14: raise ValueError(f"PDF structure failed: {result}")
    result.update({
        "source_pdf_sha256":placement["pdf_sha256"],
        "review_pdf_sha256":hashlib.sha256(pdf.read_bytes()).hexdigest(),
        "original_source_photographs_verified":5,
        "protocol_source_sha256":spec["source_sha256"],
        "sections": [{"id":s["id"],"title_it":s["title_it"],"status":SECTIONS[s["id"]][0],
                      "evidence":SECTIONS[s["id"]][1]} for s in spec["sections"]],
        "status_counts":counts,
        "photo_placements_below_300_ppi":low,
        "four_view_illustration_verified":False,
        "true_orthographic_side_view_verified":False,
        "production_readiness":False,
        "release_decision":"BLOCKED / NOT APPROVED - USER REVIEW REQUIRED",
    })
    write_audit(result,directory/"AP01_v005_18_SECTION_QC_REPORT.json")
    # Contact sheet for rapid independent page-level visual inspection.
    with fitz.open(pdf) as final:
        thumbs=[]
        for page in final:
            pix=page.get_pixmap(matrix=fitz.Matrix(0.32,0.32),alpha=False)
            thumbs.append(Image.frombytes("RGB",(pix.width,pix.height),pix.samples))
    tw=max(im.width for im in thumbs);th=max(im.height for im in thumbs)
    contact=Image.new("RGB",(4*tw,4*(th+27)),(238,237,235))
    draw=ImageDraw.Draw(contact)
    for i,im in enumerate(thumbs):
        x=(i%4)*tw;y=(i//4)*(th+27)
        contact.paste(im,(x,y+22))
        draw.text((x+7,y+5),f"PAGE {i+1:02d}",fill=(30,30,30))
    contact.save(directory/"AP01_v005_ALL_PAGES_CONTACT_SHEET.png",optimize=True)
    return result


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",default="trial_delivery")
    args=parser.parse_args()
    report=build_v005(Path(args.output_dir))
    print(json.dumps({"pdf":PDF_NAME,"pages":report["pages"],
                      "status":report["status"],"section_counts":report["status_counts"],
                      "sha256":report["review_pdf_sha256"],
                      "release":report["release_decision"]},indent=2))
