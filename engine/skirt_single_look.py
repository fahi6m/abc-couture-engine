"""Evidence-constrained single-skirt dossier from a conversation slide."""

import hashlib
import json
from pathlib import Path

import fitz
from PIL import Image
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from engine.artwork_lock import verify_locked_artwork

PAGE = landscape(A4)
SKU = "F4DE8ZGDD0VS8400"
TITLES = (
    "SOURCE STATUS / COVER", "FOUR-VIEW COUTURE ILLUSTRATION",
    "TECHNICAL FLATS & PATTERN STUDIES", "CONSTRUCTION & ACCESSORIES",
    "ORIGINAL REFERENCE STATUS", "FABRIC, TRIM & COLOUR REGISTER",
)


def produce(project: Path) -> dict:
    art = project / "generated/four_view_couture.png"
    verify_locked_artwork("skirt_review_pdf", art)
    output = project / "output"
    output.mkdir(parents=True, exist_ok=True)
    pdf = output / f"ABC_Couture_{SKU}_SINGLE_LOOK_REVIEW.pdf"
    c = Canvas(str(pdf), pagesize=PAGE)
    w, h = PAGE
    c.setTitle(f"ABC Couture {SKU} — evidence review, not final approval")
    with Image.open(art) as image:
        native = image.size

    def text(s, x, y, size=9, bold=False):
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(x, y, s)

    def lines(items, x, y, lead=17):
        for item in items:
            text(item, x, y)
            y -= lead

    def head(n, title):
        c.bookmarkPage(f"page{n}")
        text(f"ABC / {SKU} / {title}", 28, h - 32, 12, True)
        c.line(28, h - 42, w - 28, h - 42)
        text(f"LOOK 1 OF 1 · PDF {n} OF 6", w - 185, 22, 8)

    def art_image(x, y, bw, bh):
        iw, ih = native
        scale = min(bw / iw, bh / ih)
        pw, ph = iw * scale, ih * scale
        c.drawImage(
            ImageReader(str(art)), x + (bw - pw) / 2, y + (bh - ph) / 2,
            width=pw, height=ph,
        )
        return round(iw * 72 / pw, 1)

    # Cover is explicit about the unavailable original image; generated artwork
    # must not be passed off as a source photograph.
    head(1, TITLES[0])
    text("JACQUARD SKIRT WITH EMBROIDERY", 45, h - 88, 20, True)
    lines([
        "Dolce & Gabbana · source slide: WOMEN'S T-SHIRTS AND SWEATSHIRTS · 001 / 209",
        "Source colour: Multicolor · selected look: skirt only",
        "ORIGINAL SLIDE IMAGE BYTES NOT AVAILABLE IN WORKSPACE",
        "No generated image is labelled an original photograph.",
        "This review PDF cannot be approved as a complete ABC dossier.",
    ], 45, h - 120, 23)
    text("Click a section:", 45, h - 275, 10, True)
    for n, title in enumerate(TITLES[1:], 2):
        yy = h - 300 - (n - 2) * 29
        text(f"{n}. {title}", 55, yy)
        c.linkRect("", f"page{n}", (50, yy - 4, w - 35, yy + 14))
    c.showPage()

    head(2, TITLES[1])
    ppi = art_image(25, 78, w - 50, h - 132)
    for x, label in ((180, "FRONT"), (344, "TRUE SIDE"), (504, "THREE-QUARTER"), (700, "BACK")):
        text(label, x, 68, 8, True)
    text("GENERATED REVIEW ART · FIDELITY NOT APPROVED · TRUE SIDE TBC · SHOES: ADDED STYLING / PROPOSED", 28, 46, 7)
    c.showPage()

    head(3, TITLES[2])
    for x, title in ((42, "FRONT FLAT / OBSERVED"), (305, "BACK FLAT / PARTIAL")):
        c.rect(x, 125, 220, 360)
        text(title, x + 12, 462, 9, True)
        p = c.beginPath()
        p.moveTo(x + 58, 413)
        p.lineTo(x + 170, 413)
        p.lineTo(x + 190, 202)
        p.lineTo(x + 36, 202)
        p.close()
        c.drawPath(p)
        c.line(x + 58, 397, x + 170, 397)
        if x > 300:
            c.setDash(3, 3)
            c.line(x + 114, 395, x + 114, 215)
            c.setDash()
            text("CENTER BACK ZIP / SOURCE TEXT", x + 10, 146, 7)
        else:
            text("LOW WAIST / SOURCE TEXT", x + 12, 146, 7)
    c.rect(553, 125, 253, 360)
    text("PATTERN FEASIBILITY / TBC", 565, 462, 9, True)
    lines([
        "Separate actual pieces: UNSEEN / TBC",
        "Cut lines / sewing lines: LAB TBC",
        "Matching edges / notches: LAB TBC",
        "Grain, seam allowance: LAB TBC",
        "Lining shape and join: LAB TBC",
        "NOT TO SCALE - NON IN SCALA",
        "Source text: center-back 35 cm",
        "on Italian size 40 only.",
    ], 565, 431, 27)
    c.showPage()

    head(4, TITLES[3])
    for x, title in (
        (40, "A / WAIST BAND"), (302, "B / COVERED ZIP"),
        (564, "C / EMBELLISHMENT"),
    ):
        c.rect(x, 235, 236, 250)
        text(title, x + 12, 463, 9, True)
    c.line(65, 380, 250, 380)
    c.line(65, 367, 250, 367)
    c.setDash(4, 3)
    c.line(410, 290, 410, 425)
    c.setDash()
    c.line(399, 290, 421, 290)
    c.line(399, 425, 421, 425)
    for yy in (300, 345, 390):
        for xx in (595, 635, 675, 715, 755):
            c.circle(xx, yy, 4, stroke=1, fill=0)
    lines([
        "VECTOR STUDIES: visible waistband and scattered reflective embellishment are OBSERVED.",
        "Covered center-back zip and lining are SOURCE TEXT; actual mechanism/attachment UNSEEN / TBC.",
        "PROPOSED / TBC: 1 confirm skirt shell; 2 trial waistband; 3 verify embellishment",
        "attachment; 4 fit sample; 5 confirm covered zip and lining; 6 finish hem.",
        "QC: low-waist fit, symmetry, motif/stone placement, attachment strength, zip function.",
        "Shoes, top and bag on source model are STYLING REFERENCES, not skirt components.",
    ], 42, 202, 20)
    c.showPage()

    head(5, TITLES[4])
    text("ORIGINAL REFERENCE PHOTOGRAPHS: BLOCKED", 45, h - 100, 16, True)
    lines([
        "The user supplied a visible slide in the conversation but no downloadable image file.",
        "Its original photograph bytes and native pixel dimensions cannot be preserved or audited.",
        "Visible slide areas: isolated skirt front, worn full figure, front garment detail,",
        "lower front detail, isolated skirt back, and embellishment/zip close-up.",
        "No generated artwork has been substituted for the original reference plate.",
        "Supply the original slide image/PDF file to complete this page at source resolution.",
    ], 45, h - 145, 28)
    c.showPage()

    head(6, TITLES[5])
    rows = [
        ("F01", "Gold/multicolour jacquard skirt shell", "Fibre %, weight, structure: LAB TBC"),
        ("F02", "Lining / source text", "Fibre %, opacity, attachment: LAB TBC"),
        ("T01", "Reflective embroidery / visible decoration", "Material, attachment, count: LAB TBC"),
        ("T02", "Covered center-back zip / source text", "Type, length, tape, slider: LAB TBC"),
    ]
    yy = 456
    for code, name, unknown in rows:
        c.rect(42, yy - 70, 755, 76)
        text(code, 55, yy - 15, 10, True)
        text(name, 115, yy - 15)
        text(unknown, 115, yy - 35)
        text("Pantone TBC · source: user-provided visible slide / lab confirmation pending", 115, yy - 55, 7)
        yy -= 84
    lines([
        "COMPOSITION TBC - LAB / SUPPLIER TO CONFIRM.",
        "APPROXIMATE VISUAL MATCH - TO BE CONFIRMED WITH PHYSICAL SWATCH.",
        "Stretch, recovery, thickness, useful width, motif repeat: LAB MUST CONFIRM.",
    ], 42, 90, 18)
    c.save()
    document = fitz.open(pdf)
    result = {
        "pdf": str(pdf),
        "pages": len(document),
        "landscape": all(p.rect.width > p.rect.height for p in document),
        "index_links": len(document[0].get_links()),
        "generated_asset_native_px": list(native),
        "generated_asset_sha256": hashlib.sha256(art.read_bytes()).hexdigest(),
        "generated_asset_effective_ppi": ppi,
        "raster_ppi_target": 300,
        "raster_ppi_target_met": ppi >= 300,
        "original_reference_images_embedded": 0,
        "pdf_images_by_page": [len(page.get_images()) for page in document],
        "page_text_outside_media_box": sum(
            not page.rect.contains(fitz.Rect(span["bbox"]))
            for page in document
            for block in page.get_text("dict")["blocks"]
            if block["type"] == 0
            for line in block["lines"]
            for span in line["spans"]
        ),
        "original_reference_preservation": "BLOCKED: inline slide has no downloadable file",
        "visual_fidelity": "FAIL: surface and embellishment placement differ from visible slide",
        "technical_completeness": "PARTIAL / TBC",
        "production_status": "NOT APPROVED",
    }
    (output / "HIGH_DEFINITION_AUDIT.json").write_text(json.dumps(result, indent=2) + "\n")
    document.close()
    return result
