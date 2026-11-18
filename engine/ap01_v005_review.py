"""Create a source-constrained AP-01 v005 *review* dossier.

No existing source, PDF, artwork lock, or generated plate is modified.
Append five A3 landscape evidence/engineering sheets to immutable v004.
All production measurements and unobserved construction remain TBC.
"""
from __future__ import annotations

import hashlib
import json
import textwrap
from pathlib import Path

import fitz
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from engine.ap01_evidence_recovery import V4, OUTPUT, SOURCE, VIEW_PHOTOS, PAGE_TYPES
from engine.quality_gate_experimental import audit_dossier, write_audit

PAGE = landscape(A3)
W, H = PAGE
NAVY = colors.HexColor("#1D2835")
GOLD = colors.HexColor("#977D57")
GREY = colors.HexColor("#596471")
PAPER = colors.HexColor("#F7F5F1")
LINE = colors.HexColor("#D9D5CE")
WHITE = colors.white

FRONT = V4 / "reference_original/photo_02_product_front.png"
BACK = V4 / "reference_original/photo_05_product_back.png"
MODEL = V4 / "reference_original/photo_01_model_front.png"
SIDE = V4 / "reference_original/photo_04_model_side.png"
QUARTER = V4 / "reference_original/photo_03_model_threequarter.png"
PHOTOS = [FRONT, BACK, MODEL, SIDE, QUARTER]
SUPPLEMENTS = (
    ("SOURCE / VIEW ATLAS", "original_references"),
    ("OBSERVATION / CONSTRUCTION LEDGER", "technical_drawing"),
    ("MATERIAL / COMPONENT REGISTER", "construction_details"),
    ("18-SECTION PROTOCOL TRACE", "construction_details"),
    ("RELEASE / QUALITY DECISION", "construction_details"),
)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def line(c, text, x, y, size=10, bold=False, colour=NAVY):
    c.setFillColor(colour)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    c.drawString(x, y, str(text))


def wrap(c, text, x, y, width_chars=80, size=9, leading=13, colour=GREY, bold=False):
    for item in textwrap.wrap(text, width=width_chars, break_long_words=False):
        line(c, item, x, y, size=size, colour=colour, bold=bold)
        y -= leading
    return y


def block(c, x, y, width, height, title):
    c.setFillColor(PAPER)
    c.roundRect(x, y, width, height, 5, stroke=0, fill=1)
    c.setStrokeColor(LINE)
    c.roundRect(x, y, width, height, 5, stroke=1, fill=0)
    line(c, title, x+15, y+height-26, size=11, bold=True)


def header(c, number, name, caption):
    c.setFillColor(WHITE)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.rect(0, H-10, W, 10, stroke=0, fill=1)
    line(c, "ABC / COUTURE ENGINE", 43, H-44, size=11, bold=True)
    line(c, "AP-01  /  COEUR DE CREME  /  CLARAMAE BALCONETTE BRA", 43, H-65, size=8, colour=GREY)
    line(c, name, 43, H-113, size=25, bold=True)
    line(c, caption, 44, H-135, size=10, colour=GREY)
    c.setStrokeColor(LINE)
    c.line(43, H-150, W-43, H-150)
    c.line(43, 40, W-43, 40)
    line(c, "EXPERIMENTAL / NOT APPROVED  -  SOURCE-CONSTRAINED REVIEW, NOT CUTTING INSTRUCTIONS", 43, 24, size=8, colour=GREY)
    line(c, f"{number} / 15", W-83, 24, size=9, bold=True)


def photo(c, path, x, y, w, h, audit, page, label):
    with Image.open(path) as im:
        pw, ph = im.size
    scale = min(w/pw, h/ph)
    dw, dh = pw*scale, ph*scale
    c.drawImage(ImageReader(str(path)), x+(w-dw)/2, y+(h-dh)/2, width=dw, height=dh, mask="auto")
    effective_ppi = min(pw*72/dw, ph*72/dh)
    audit.append({"page":page, "file":str(path.relative_to(V4)), "label":label,
                  "sha256":digest(path), "native_px":[pw,ph], "effective_ppi":round(effective_ppi,1)})
    return effective_ppi


def confirm_originals():
    highdef = json.loads((V4 / "output/HIGH_DEFINITION_AUDIT_v004.json").read_text())
    if digest(OUTPUT) != highdef["pdf_sha256"]:
        raise ValueError("Immutable v004 PDF checksum mismatch")
    source = json.loads(SOURCE.read_text())
    expected = {Path(p["file"]).name:p["sha256"] for p in source["source_photographs"]}
    for path in PHOTOS:
        if digest(path) != expected[path.name]:
            raise ValueError(f"Original photo checksum mismatch: {path.name}")
    with fitz.open(OUTPUT) as original:
        if len(original) != 10 or any(p.rect.width < p.rect.height for p in original):
            raise ValueError("Source v004 document architecture has changed")
    return expected


def atlas(c, placements):
    header(c, 11, "SOURCE VIEW ATLAS", "Four viewpoint slots are original photographs, not newly generated couture illustrations.")
    specs = [
        ("FRONT / PRODUCT", FRONT, "OBSERVED: front cups, two straps, ruffle, bow, underwire."),
        ("TRUE SIDE / WORN", SIDE, "OBSERVED: side profile and band. Model styling not part of the bra."),
        ("THREE-QUARTER / WORN", QUARTER, "OBSERVED: orientation and fit appearance. Fit cannot be dimensioned."),
        ("BACK / PRODUCT", BACK, "OBSERVED: back closure, band, straps. Hidden build unseen."),
    ]
    for i, (title, path, note) in enumerate(specs):
        x=43+i*278
        block(c,x,187,262,466,title)
        ppi=photo(c,path,x+13,264,235,340,placements,11,title)
        wrap(c,note,x+15,238,35,8,11)
        line(c,f"SOURCE PHOTO / {ppi:.0f} EFFECTIVE PPI",x+15,205,7,colour=GREY)
    line(c,"Native sources limit print sharpness. DO NOT UPSCALE and claim added detail.",44,119,10,bold=True)
    line(c,"Four-view model illustration: REUSED PRIOR ART / NOT VERIFIED. No new illustrated side/back is certified.",44,96,9,colour=GREY)
    c.showPage()


def geometry(c,placements):
    header(c, 12, "OBSERVED GARMENT / EVIDENCE REGISTER", "Photographic tracing board: observations are not evidence of hidden seam or pattern construction.")
    block(c,43,185,520,468,"01 / FRONT / ORIGINAL")
    photo(c,FRONT,76,300,454,299,placements,12,"front original")
    block(c,580,185,566,468,"02 / BACK / ORIGINAL")
    photo(c,BACK,612,300,502,299,placements,12,"back original")
    front = [
        ("A","Cup edges / heart motif / cream ruffle","OBSERVED"),
        ("B","Visible black cup framing / wire arc","OBSERVED"),
        ("C","Centre-front bow / bridge outline","OBSERVED"),
        ("D","Panel seams, wire gauge, elastic widths","LAB MUST CONFIRM"),
    ]
    back = [
        ("E","Centre-back hook-and-eye appearance","OBSERVED"),
        ("F","Band and shoulder-strap position","OBSERVED"),
        ("G","Hook count / stitch path / elastic recovery","UNSEEN / TBC"),
        ("H","Industrial grading and actual dimensions","LAB MUST CONFIRM"),
    ]
    for rows,x in ((front,60),(back,597)):
        for k,(letter,detail,status) in enumerate(rows):
            yy=282-23*k
            line(c,letter, x, yy, 9, True, GOLD)
            line(c,detail,x+25,yy,8)
            line(c,status,x+315,yy,7,colour=GREY)
    line(c,"No invented zipper, industrial seam allowance, stitch density, fibre composition or production dimensions.",46,114,10,bold=True)
    line(c,"Product photos are preserved byte-for-byte; panel layout is for inspection only.",46,92,9,colour=GREY)
    c.showPage()


def materials(c,placements):
    header(c,13,"MATERIALS / COMPONENTS / PROCUREMENT REGISTER","Fxx/Txx/Hxx/Sxx codes inherit the v004 register; specifications remain evidence-gated.")
    rows=[
        ("F01","Black mesh / band","Visible mesh band", "OBSERVED surface; fibre/stretch/weight TBC"),
        ("F02","Cream sheer tulle / cup","Cup underlayer", "OBSERVED appearance; exact layering TBC"),
        ("T01","Heart lace and ruffle","Upper cup edge", "OBSERVED motif; repeat/stitch/width TBC"),
        ("T02","Black bows / trims","Centre front, straps","OBSERVED appearance; construction TBC"),
        ("H01","Hook-and-eye","Centre-back closure","OBSERVED presence; type/count/spacing TBC"),
        ("S01","Adjustable straps","Left and right shoulders","OBSERVED presence; load/stretch TBC"),
    ]
    header_y=645
    c.setFillColor(NAVY)
    c.roundRect(43, header_y, W-86, 40, 3,stroke=0,fill=1)
    for title, xx in (("CODE",55),("COMPONENT",130),("POSITION",420),("EVIDENCE / OPEN SPECIFICATION",683)):
        line(c,title,xx,header_y+15,9,True,WHITE)
    for index,(code,name,position,evidence) in enumerate(rows):
        y=header_y-73*(index+1)
        if index%2==0:
            c.setFillColor(PAPER);c.rect(43,y,W-86,71,stroke=0,fill=1)
        c.setStrokeColor(LINE);c.line(43,y,W-43,y)
        line(c,code,55,y+40,12,True,GOLD)
        wrap(c,name,130,y+43,35,9,15,NAVY)
        wrap(c,position,420,y+43,28,9,14,NAVY)
        wrap(c,evidence,683,y+45,50,9,14,GREY)
    line(c,"PROCUREMENT HOLD: missing verified fibre %, textile width, stretch recovery, closure dimensions and physical colour swatches.",45,139,10,True)
    wrap(c,"No Pantone, weights, stitch counts, grading or pattern tolerances are invented. Supplier and atelier laboratory confirmation is required before material purchasing or cutting.",45,114,144,9,13)
    c.showPage()


def protocol(c,placements, spec):
    header(c,14,"ITALIAN ABC PROTOCOL / 18-SECTION TRACE","Exact source section titles; status is evidence-based, not a replacement for human technical approval.")
    statuses=[
        ("PASS","Identity AP-01; source verified"),
        ("PASS","15 A3 landscape pages"),
        ("PASS","Original four boards + supplements"),
        ("PASS","Original cover preserved"),
        ("BLOCKED","New four-view illustrated plate unavailable"),
        ("PARTIAL","Flats and proposed pattern only"),
        ("PARTIAL","Construction schematic; internal TBC"),
        ("PASS","Original image atlas + sources"),
        ("PASS","Additional review and trace sheets"),
        ("PARTIAL","Garment fidelity not confirmed"),
        ("PARTIAL","Prior plate style reused; no new illustration"),
        ("PARTIAL","Sheer layers visually interpreted"),
        ("PARTIAL","Textile composition and stitch unknown"),
        ("PARTIAL","Model styling clearly separated"),
        ("PARTIAL","Stable material codes; lab fields TBC"),
        ("BLOCKED","Dimensions/grading/physical fit unavailable"),
        ("PARTIAL","A3 geometry yes; image PPI below 300"),
        ("BLOCKED","Not production- or user-approved"),
    ]
    for idx, section in enumerate(spec["sections"]):
        column=0 if idx<9 else 1
        k=idx if idx<9 else idx-9
        x=43 if column==0 else 602
        y=663-k*59
        status,note=statuses[idx]
        c.setFillColor(PAPER if k%2==0 else WHITE)
        c.rect(x,y-47,540,54,stroke=0,fill=1)
        line(c,f"{idx+1:02d}",x+9,y-10,11,True,GOLD)
        line(c,section["title_it"],x+42,y-9,8,True)
        line(c,status,x+42,y-26,8,True,colors.HexColor("#A04D3A") if status=="BLOCKED" else GREY)
        wrap(c,note,x+135,y-26,68,8,11,GREY)
    c.setStrokeColor(LINE);c.line(43,112,W-43,112)
    line(c,"SOURCE: protocol/protocol_spec.json  /  authoritative Italian PDF remains immutable.",46,86,9,colour=GREY)
    c.showPage()
    return [{"section_id":i+1,"source_title_it":x["title_it"],"status":statuses[i][0],
             "evidence_note":statuses[i][1]} for i,x in enumerate(spec["sections"])]


def decision(c, placements, protocol_rows, old_hash):
    header(c,15,"RELEASE / QUALITY DECISION","Explicitly separates machine-readable structure, source authenticity and human couture approval.")
    block(c,43,394,1103,270,"RELEASE STATUS  /  NOT APPROVED")
    line(c,"SOURCE PHOTO INTEGRITY",65,598,12,True)
    line(c,"PASS / 5 of 5 photo hashes match the frozen evidence manifest.",505,598,11,colour=GREY)
    line(c,"PAGE STRUCTURE",65,555,12,True)
    line(c,"PASS / 15 A3 landscape review pages, original 10 copied unchanged.",505,555,11,colour=GREY)
    line(c,"ILLUSTRATED FOUR-VIEW FIDELITY",65,512,12,True)
    line(c,"NOT VERIFIED / prior artwork reused; no new illustration.",505,512,11,colour=GREY)
    line(c,"PATTERN / CUTTING READINESS",65,469,12,True)
    line(c,"BLOCKED / measurements, grades, internal layers and lab specs unknown.",505,469,11,colour=GREY)
    block(c,43,169,540,205,"IMMUTABLE SOURCE / PROVENANCE")
    wrap(c,"v004 original PDF SHA-256:",62,332,72,9,14)
    wrap(c,old_hash,62,308,72,9,14,NAVY,True)
    line(c,"Photographs: byte-preserved and independently hashed.",62,261,9,colour=GREY)
    line(c,"New v005 PDF: appended supplement, no source overwrite.",62,238,9,colour=GREY)
    block(c,602,169,544,205,"OPEN GATES / ATELIER & USER REVIEW")
    items=[
        "New source-matched four-view couture illustration",
        "Measured physical sample and grading / pattern block",
        "Textile, lace, trim and closure laboratory specifications",
        "Independent visual comparison and explicit user sign-off",
    ]
    for i,item in enumerate(items):
        line(c,f"{i+1:02d}  {item}",620,325-i*36,9,colour=GREY)
    line(c,"This dossier documents available evidence; it does not certify factory-ready technical patterns.",47,111,10,True)
    line(c,"Release decision cannot become APPROVED from CI, PDF validity, or manifest presence alone.",47,88,9,colour=GREY)
    c.showPage()


def build_review(destination):
    destination=Path(destination)
    destination.mkdir(parents=True,exist_ok=True)
    checks=confirm_originals()
    protocol_source=Path("protocol/protocol_spec.json")
    if not protocol_source.is_file():
        protocol_source=Path(__file__).resolve().parents[1]/"protocol/protocol_spec.json"
    spec=json.loads(protocol_source.read_text())
    source_hash=digest(OUTPUT)
    supplemental=destination/"ABC_AP01_v005_supplemental.pdf"
    target=destination/"ABC_AP01_v005_EVIDENCE_REVIEW_NOT_APPROVED.pdf"
    placements=[]
    c=Canvas(str(supplemental),pagesize=PAGE,pageCompression=1,invariant=1)
    c.setTitle("ABC AP-01 v005 | source evidence review | NOT APPROVED")
    atlas(c,placements)
    geometry(c,placements)
    materials(c,placements)
    protocol_rows=protocol(c,placements,spec)
    decision(c,placements,protocol_rows,source_hash)
    c.save()
    with fitz.open(OUTPUT) as existing,fitz.open(supplemental) as new,fitz.open() as combined:
        combined.insert_pdf(existing)
        combined.insert_pdf(new)
        if len(combined)!=15:
            raise ValueError("Expected 15 pages after evidence supplement")
        combined.set_metadata({"title":"ABC-AP-01 v005 | Experimental Evidence Review | Not Approved",
                               "subject":"Source-constrained couture trial; production gates remain blocked"})
        combined.save(target,garbage=3,deflate=True)
    page_types=list(PAGE_TYPES)+[p[1] for p in SUPPLEMENTS]
    with fitz.open(target) as doc:
        pages=[{"page":i+1,"type":page_types[i],"look_id":"ABC-AP-01",
                "page_size_pt":[round(page.rect.width,2),round(page.rect.height,2)],
                "source":"v004 immutable" if i<10 else "v005 supplemental"}
               for i,page in enumerate(doc)]
    view_manifest={}
    for slot,filename in VIEW_PHOTOS.items():
        src=V4/"reference_original"/filename
        view_manifest[slot]={"source":str(src),"sha256":digest(src),
                             "evidence_state":"OBSERVED",
                             "representation":"ORIGINAL PHOTO / NOT AN ILLUSTRATION"}
    report=audit_dossier(target,look_count=1,page_manifest=pages,
                         view_manifest={"ABC-AP-01":view_manifest})
    report.update({
        "source_v004_sha256":source_hash,
        "source_checksums_verified":len(checks),
        "v005_sha256":digest(target),
        "page_count_expected":15,
        "four_view_illustration_verified":False,
        "pattern_cutting_ready":False,
        "release_decision":"NOT APPROVED / USER REVIEW REQUIRED",
        "protocol_18_sections":protocol_rows,
        "source_placements":placements,
        "placed_sources_below_300ppi":sum(p["effective_ppi"]<300 for p in placements),
    })
    write_audit(report,destination/"ABC_AP01_v005_QC.json")
    (destination/"ABC_AP01_v005_Page_Manifest.json").write_text(json.dumps(pages,indent=2)+"\n")
        # The published manifest is portable; the in-process audit above uses absolute paths.
    repo_root=Path(__file__).resolve().parents[1]
    portable_views={slot:{**entry,"source":str(Path(entry["source"]).relative_to(repo_root))}
                    for slot,entry in view_manifest.items()}
    (destination/"ABC_AP01_v005_View_Manifest.json").write_text(json.dumps({"ABC-AP-01":portable_views},indent=2)+"\n")
    return report


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",default="review_outputs")
    args=parser.parse_args()
    result=build_review(args.output_dir)
    print(json.dumps({"status":result["status"],"pages":result["pages"],
        "issues":result["issues"],"release_decision":result["release_decision"],
        "sha256":result["v005_sha256"],
        "source_placements_below_300ppi":result["placed_sources_below_300ppi"]},indent=2))
    if result["status"]=="FAIL":
        raise SystemExit(2)
