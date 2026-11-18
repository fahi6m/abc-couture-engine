"""AP-01 v006: corrected photographic view semantics and evidence-gated A3 review.

Preserves v004/v005 artwork, sources and all prior published PDF files. The
side-angle photograph is *not* an orthographic true-side illustration.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

from engine.ap01_evidence_recovery import V4, SOURCE, VIEW_PHOTOS
from engine.view_semantics import classify_source_views, assess_four_view_illustration
from engine.quality_gate_experimental import audit_dossier, write_audit

BASE_NAME = "ABC_AP01_v005_EVIDENCE_REVIEW_NOT_APPROVED.pdf"
PDF_NAME = "ABC_AP01_v006_CORRECTED_VIEW_SEMANTICS_NOT_APPROVED.pdf"
NAVY = (0.12, 0.16, 0.22)
GREY = (0.41, 0.43, 0.45)
PAPER = (0.97, 0.96, 0.94)
DANGER = (0.57, 0.26, 0.19)
A3 = (1190.55, 841.89)


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _text(page, x, y, value, size=11, bold=False, color=NAVY):
    page.insert_text((x, y), str(value), fontname="hebo" if bold else "helv",
                     fontsize=size, color=color)


def _panel(page, rect, title):
    page.draw_rect(rect, fill=PAPER, color=(0.84, 0.82, 0.8), width=0.75)
    _text(page, rect.x0+14, rect.y0+28, title, 14, True)


def _image(page, path, rect):
    page.insert_image(rect, filename=str(path), keep_proportion=True)


def _source_evidence():
    evidence = json.loads(SOURCE.read_text(encoding="utf8"))
    known = {Path(item["file"]).name: item["sha256"]
             for item in evidence["source_photographs"]}
    mapping = {}
    for slot, filename in VIEW_PHOTOS.items():
        asset = V4 / "reference_original" / filename
        if not asset.is_file() or _sha(asset) != known.get(filename):
            raise ValueError(f"Original source photograph integrity failed: {filename}")
        mapping[slot] = str(asset)
    return classify_source_views(mapping), known


def _correct_mislabel(page):
    """Redact the inaccurate title; keep background, photographs and graphics."""
    matches = page.search_for("TRUE SIDE / WORN")
    if len(matches) != 1:
        raise ValueError(f"Expected one TRUE SIDE / WORN label, got {len(matches)}")
    box = matches[0]
    # Padded to erase text antialiasing, but stays inside its title line.
    erase = fitz.Rect(box.x0-0.5, box.y0-0.4, box.x1+1, box.y1+0.4)
    # Existing source atlas panel background is light gray; redraw only title.
    page.add_redact_annot(erase, fill=(0.97, 0.96, 0.94))
    page.apply_redactions(images=0, graphics=0)
    page.insert_text((box.x0, box.y1-1.9), "SIDE ANGLE / WORN",
                     fontsize=8.8, fontname="hebo", color=NAVY)
    if page.search_for("TRUE SIDE / WORN"):
        raise ValueError("Old misleading label remains after correction")
    if not page.search_for("SIDE ANGLE / WORN"):
        raise ValueError("Corrected side-angle label absent")


def _annex(page, mapping, verdict):
    page.draw_rect(fitz.Rect(0, 0, A3[0], 10), fill=NAVY, color=None)
    _text(page, 42, 46, "ABC / COUTURE ENGINE", 11, True)
    _text(page, 42, 68, "AP-01 / COEUR DE CREME / CLARAMAE BALCONETTE BRA", 9)
    _text(page, 42, 111, "SIDE-VIEW EVIDENCE / GEOMETRY GATE", 23, True)
    _text(page, 42, 135, "Source photographs are not certified couture illustrations or orthographic flats.", 11)
    page.draw_line((43, 154), (1148, 154), color=(0.76, 0.72, 0.64))

    _panel(page, fitz.Rect(43, 178, 490, 660), "OBSERVED / SIDE-ANGLE PHOTOGRAPH")
    _image(page, mapping["true_side"]["asset"],
           fitz.Rect(70, 218, 455, 605))
    _text(page, 58, 630, "Source projection: SIDE ANGLE / WORN", 10, True)

    _panel(page, fitz.Rect(511, 178, 1147, 660), "REQUIRED TECHNICAL VIEW / NOT VERIFIED")
    _text(page, 535, 247, "TRUE ORTHOGRAPHIC SIDE: MISSING", 18, True, DANGER)
    _text(page, 535, 295, "A model side-angle photo does not establish:", 12)
    for k, item in enumerate((
        "01  Camera-calibrated side silhouette or scale",
        "02  Concealed seam paths / internal cup layering",
        "03  Orthographic strap and back-band geometry",
        "04  Production dimensions, wire shape or closure mechanics",
        "05  Source-matched, user-reviewed technical illustration",
    )):
        _text(page, 547, 332+40*k, item, 11)
    page.draw_rect(fitz.Rect(535, 562, 1121, 621), fill=(1.0, 0.96, 0.93),
                   color=(0.85, 0.73, 0.65), width=1)
    _text(page, 551, 584, "STATUS: BLOCKED / TBC", 12, True, DANGER)
    _text(page, 551, 604, "Do not substitute source-angle photography for a drawing.", 10)

    _text(page, 44, 708, "View availability: front / side angle / three-quarter / back SOURCE PHOTOS verified.", 12, True)
    _text(page, 44, 739, "Four-view ILLUSTRATION accuracy: NOT VERIFIED. No new illustration is claimed.", 12)
    _text(page, 44, 767, "Italian ABC Protocol: 6 PASS, 9 PARTIAL, 3 BLOCKED (v005 review baseline).", 11)
    _text(page, 44, 810, "EXPERIMENTAL / NOT APPROVED / DO NOT CUT PATTERNS FROM THIS DOCUMENT", 10, True, DANGER)
    _text(page, 1116, 810, "16 / 16", 9)


def build_v006(v005_dir: Path, output_dir: Path) -> dict:
    v005_dir = Path(v005_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    original = v005_dir / BASE_NAME
    previous_qc = json.loads((v005_dir/"ABC_AP01_v005_QC.json").read_text(encoding="utf8"))
    if _sha(original) != previous_qc["v005_sha256"]:
        raise ValueError("Input v005 PDF checksum mismatch")
    mapping, hashes = _source_evidence()
    verdict = assess_four_view_illustration(mapping)
    if verdict["status"] != "BLOCKED":
        raise ValueError("Photos unexpectedly accepted as accurate couture illustration")
    result_pdf = output_dir / PDF_NAME
    if result_pdf.exists():
        raise FileExistsError("Refusing to overwrite immutable v006 review PDF")
    with fitz.open(original) as src, fitz.open() as dest:
        if len(src) != 15:
            raise ValueError("Expected 15 pages in source v005")
        dest.insert_pdf(src)
        _correct_mislabel(dest[10])
        page = dest.new_page(width=A3[0],height=A3[1])
        _annex(page,mapping,verdict)
        dest.set_metadata({
            "title": "ABC AP-01 v006 / Corrected Side-View Semantics / NOT APPROVED",
            "subject": "Source-angle evidence not orthographic; illustration and pattern fidelity blocked",
        })
        dest.save(result_pdf,garbage=3,deflate=True)

    page_manifest = json.loads((v005_dir/"ABC_AP01_v005_Page_Manifest.json").read_text())
    page_manifest.append({"page":16,"type":"supplementary_pages","look_id":"ABC-AP-01"})
    # Structural page manifest uses source files (unchanged) and explicitly
    # separates photographic source availability from generated illustrations.
    raw_views = json.loads((v005_dir/"ABC_AP01_v005_View_Manifest.json").read_text())["ABC-AP-01"]
    source_views = {}
    for slot, record in raw_views.items():
        absolute = Path(record["source"])
        if not absolute.is_absolute():
            absolute = Path(__file__).resolve().parents[1] / absolute
        source_views[slot] = {**record, "source": str(absolute)}
    pdf_audit = audit_dossier(
        result_pdf, look_count=1, page_manifest=page_manifest,
        view_manifest={"ABC-AP-01":source_views},
    )
    if pdf_audit["issues"] or pdf_audit["pages"] != 16:
        raise ValueError(f"v006 structural PDF gate rejected output: {pdf_audit['issues']}")
    # Preserve the Italian protocol assessment rather than substituting a
    # structural-PDF pass for couture garment approval.
    protocol = previous_qc["protocol_18_sections"]
    counts = {state: sum(x["status"] == state for x in protocol)
              for state in ("PASS", "PARTIAL", "BLOCKED")}
    report = {
        "status":"BLOCKED / NOT APPROVED",
        "pdf": PDF_NAME,
        "pdf_sha256":_sha(result_pdf),
        "source_v005_sha256":_sha(original),
        "page_count":16,
        "source_photo_checksums_verified":len(hashes),
        "corrected_true_side_label":True,
        "source_views":mapping,
        "illustration_gate":verdict,
        "protocol_status_counts":counts,
        "protocol_18_sections":protocol,
        "visual_fidelity_verified":False,
        "original_side_photo_is_orthographic":False,
        "industrial_pattern_ready":False,
        "source_image_limitations":"Native source sizes and 300-PPI constraints remain",
        "decision":"BLOCKED / USER VISUAL REVIEW PENDING",
    }
    write_audit(report,output_dir/"ABC_AP01_v006_SEMANTIC_QC.json")

    # Render page 11, the new annex, and all-page contact sheet for independent
    # human-facing visual inspection.
    with fitz.open(result_pdf) as doc:
        for n in (11,16):
            pix=doc[n-1].get_pixmap(matrix=fitz.Matrix(0.8,0.8),alpha=False)
            pix.save(output_dir/f"ABC_AP01_v006_page_{n:02d}.png")
        thumbs = []
        for page in doc:
            pix = page.get_pixmap(matrix=fitz.Matrix(0.28, 0.28),alpha=False)
            thumbs.append(Image.frombytes("RGB",(pix.width,pix.height),pix.samples))
    tw, th = thumbs[0].size
    sheet=Image.new("RGB",(4*tw,4*(th+27)),(237,237,234))
    draw=ImageDraw.Draw(sheet)
    for i, thumb in enumerate(thumbs):
        x=(i%4)*tw
        y=(i//4)*(th+27)
        sheet.paste(thumb,(x,y+22))
        draw.text((x+8,y+5),f"PAGE {i+1:02d}", fill=(26,26,26))
    sheet.save(output_dir/"ABC_AP01_v006_16_PAGE_CONTACT_SHEET.png",optimize=True)
    return report


if __name__ == "__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--source-dir",default="review_outputs")
    parser.add_argument("--output-dir",default="v006_outputs")
    args=parser.parse_args()
    report=build_v006(Path(args.source_dir),Path(args.output_dir))
    print(json.dumps({
        "pages":report["page_count"],"pdf_sha256":report["pdf_sha256"],
        "status":report["status"],"blocked_views":len(report["illustration_gate"]["blockers"]),
        "protocol":report["protocol_status_counts"]
    },indent=2))
