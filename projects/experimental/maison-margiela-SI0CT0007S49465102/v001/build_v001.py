"""Build one separately versioned, unapproved ABC gown experiment."""

import hashlib
import json
from pathlib import Path

import fitz
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
PDF = OUT / "ABC_Margiela_Hammered_Satin_Gown_EXPERIMENT_v001.pdf"
FOUR = ROOT / "generated/four_view_v001.png"
DETAIL = ROOT / "generated/detail_studies_v001.png"
BACK_DETAIL = ROOT / "generated/back_detail_v001.png"
SIZE = landscape(A4)
W, H = SIZE
INK = colors.HexColor("#292724")
IVORY = colors.HexColor("#ede8de")
PALE = colors.HexColor("#f8f6f2")
GOLD = colors.HexColor("#aa9882")
PAGES = (
    "EXPERIMENTAL VISUAL COVER",
    "PLATE 1 / FOUR-VIEW COUTURE ILLUSTRATION",
    "PLATE 2 / TECHNICAL FLATS & PATTERN FEASIBILITY",
    "PLATE 3 / CONSTRUCTION & DETAILS",
    "PLATE 4 / ORIGINAL REFERENCE STATUS",
    "FABRIC, TRIM & COLOUR REGISTER",
    "SUPPLEMENT / GENERATED DETAIL STUDIES",
    "SUPPLEMENT / OPEN-BACK DETAIL STUDY",
)
SHORT_INDEX = (
    "Four-view illustration",
    "Technical flats",
    "Construction details",
    "Original reference status",
    "Material register",
    "Generated detail studies",
    "Open-back detail study",
)


def build() -> dict:
    if PDF.exists():
        raise FileExistsError(
            f"Experimental snapshot already exists: {PDF}. "
            "Create v002 for the next design iteration; do not overwrite v001."
        )
    OUT.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(PDF), pagesize=SIZE, pageCompression=1)
    canvas.setTitle("ABC experimental v001 | Maison Margiela hammered satin gown | NOT APPROVED")
    placements = []

    def txt(value, x, y, size=8, bold=False, color=INK):
        canvas.setFillColor(color)
        canvas.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        canvas.drawString(x, y, value)

    def block(items, x, y, leading=15, size=8):
        for item in items:
            txt(item, x, y, size)
            y -= leading

    def page_head(number, heading):
        canvas.setStrokeColor(INK)
        canvas.bookmarkPage(f"p{number}")
        txt(f"ABC / EXPERIMENT v001 / SI0CT0007S49465102 / {heading}", 29, H - 30, 10, True)
        canvas.line(29, H - 39, W - 29, H - 39)
        txt(f"ONE LOOK · {number} / {len(PAGES)} · NOT APPROVED", W - 215, 22, 7)

    def image_fit(path, x, y, bw, bh, page):
        with Image.open(path) as image:
            iw, ih = image.size
        scale = min(bw / iw, bh / ih)
        pw, ph = iw * scale, ih * scale
        px, py = x + (bw - pw) / 2, y + (bh - ph) / 2
        canvas.drawImage(ImageReader(str(path)), px, py, pw, ph)
        placements.append({
            "page": page,
            "asset": str(path.relative_to(ROOT)),
            "native_px": [iw, ih],
            "placement_pt": [round(pw, 2), round(ph, 2)],
            "effective_ppi": round(iw * 72 / pw, 1),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "provenance": "account-level generated art / not an original reference",
        })

    def frame(x, y, width, height, title):
        canvas.setStrokeColor(GOLD)
        canvas.rect(x, y, width, height)
        txt(title, x + 10, y + height - 17, 8, True)
        canvas.setStrokeColor(INK)

    def front_flat(cx, top, bottom, scale=1):
        """A source-constrained outline, not a cut pattern or verified seam map."""
        shoulder = 43 * scale
        waist = 33 * scale
        hip = 43 * scale
        hem = 65 * scale
        top_y = top
        bust_y = top - 30 * scale
        waist_y = top - 105 * scale
        hip_y = top - 165 * scale
        canvas.setFillColor(PALE)
        p = canvas.beginPath()
        p.moveTo(cx - shoulder, top_y)
        p.lineTo(cx + shoulder, top_y)
        p.curveTo(cx + 48 * scale, bust_y, cx + waist, waist_y, cx + hip, hip_y)
        p.curveTo(cx + 39 * scale, bottom + 85 * scale, cx + hem, bottom + 10, cx + hem, bottom)
        p.lineTo(cx - hem, bottom)
        p.curveTo(cx - hem, bottom + 10, cx - 39 * scale, bottom + 85 * scale, cx - hip, hip_y)
        p.curveTo(cx - waist, waist_y, cx - 48 * scale, bust_y, cx - shoulder, top_y)
        p.close()
        canvas.drawPath(p, fill=1, stroke=1)
        canvas.setFillColor(IVORY)
        canvas.rect(cx - shoulder + 1, bust_y, 2 * (shoulder - 1), top_y - bust_y - 1, fill=1, stroke=0)
        canvas.setStrokeColor(GOLD)
        canvas.line(cx - shoulder, top_y, cx + shoulder, top_y)
        canvas.line(cx - shoulder + 2, bust_y, cx + shoulder - 2, bust_y)
        canvas.setStrokeColor(INK)

    def back_flat(cx, top, bottom, scale=1):
        front_flat(cx, top, bottom, scale)
        # White back opening covers the opaque front-only sketch region.
        canvas.setFillColor(colors.white)
        opening = canvas.beginPath()
        opening.moveTo(cx - 42 * scale, top - 5)
        opening.curveTo(cx - 46 * scale, top - 80 * scale, cx - 24 * scale, top - 132 * scale, cx, top - 132 * scale)
        opening.curveTo(cx + 24 * scale, top - 132 * scale, cx + 46 * scale, top - 80 * scale, cx + 42 * scale, top - 5)
        opening.close()
        canvas.drawPath(opening, fill=1, stroke=1)
        canvas.setStrokeColor(GOLD)
        canvas.line(cx - 42 * scale, top - 5, cx + 42 * scale, top - 52 * scale)
        canvas.line(cx + 42 * scale, top - 5, cx - 42 * scale, top - 52 * scale)
        canvas.setFillColor(IVORY)
        canvas.circle(cx, top - 29 * scale, 3, fill=1, stroke=1)
        canvas.setStrokeColor(INK)

    # Cover: visual but explicitly not the protocol's original-photo cover.
    page_head(1, PAGES[0])
    txt("HAMMERED SATIN GOWN", 42, H - 81, 20, True)
    txt("Maison Margiela · Project 26 · Ivory · item SI0CT0007S49465102", 42, H - 104, 9)
    image_fit(FOUR, 34, 82, 541, 366, 1)
    txt("GENERATED ART, NOT SOURCE PHOTOGRAPH", 45, 75, 8, True)
    txt("EXP v001", 595, 445, 16, True)
    block([
        "One look / eight landscape pages",
        "Visual design review only",
        "Original slide bytes unavailable",
        "Source-photo cover: BLOCKED",
        "Click a section:",
    ], 595, 417, 21, 9)
    for n, name in enumerate(SHORT_INDEX, 2):
        yy = 296 - 28 * (n - 2)
        txt(f"{n}. {name}", 598, yy, 8)
        canvas.linkRect("", f"p{n}", (590, yy - 4, W - 29, yy + 11))
    canvas.showPage()

    # Plate 1: the four required poses together, with explicit view labels.
    page_head(2, PAGES[1])
    image_fit(FOUR, 28, 82, W - 56, H - 135, 2)
    for x, name in ((155, "FRONT"), (326, "TRUE SIDE"), (505, "THREE-QUARTER"), (688, "BACK")):
        txt(name, x, 69, 8, True)
    txt("GENERATED CANDIDATE / TBC · FOOTWEAR ADDED STYLING · NOT A VERIFIED SOURCE VIEW", 30, 47, 7)
    canvas.showPage()

    # Plate 2: vector garment flat studies; true pattern shapes remain unknown.
    page_head(3, PAGES[2])
    frame(32, 124, 245, 360, "FRONT FLAT / OBSERVED OUTLINE")
    frame(292, 124, 245, 360, "BACK FLAT / PARTIAL")
    frame(552, 124, 258, 360, "PATTERN FEASIBILITY / TBC")
    front_flat(155, 442, 171, 1)
    back_flat(415, 442, 171, 1)
    txt("SHEER CHEST / SOURCE IMAGE", 48, 148, 7)
    txt("OPEN BACK + FINE STRAPS / SOURCE IMAGE", 304, 148, 7)
    block([
        "ACTUAL PIECE COUNT: UNSEEN / TBC",
        "Cut and stitch lines: LAB TBC",
        "Panel joins, notches: LAB TBC",
        "Grain and seam allowance: LAB TBC",
        "Sheer panel material: LAB TBC",
        "Back cord path: SOURCE-APPROX. / TBC",
        "NOT TO SCALE - NON IN SCALA",
        "Do not cut from these diagrams.",
    ], 563, 442, 29, 8)
    txt("Original reference inset required by protocol: BLOCKED until actual slide/photo file is supplied.", 33, 94, 7)
    canvas.showPage()

    # Plate 3: visible exterior relationships, plus a proposed sequence.
    page_head(4, PAGES[3])
    for x, label in ((33, "A / SHEER UPPER FRONT"), (299, "B / OPEN BACK & CORDS"), (565, "C / HEM POOL")):
        frame(x, 260, 245, 225, label)
    canvas.setStrokeColor(GOLD)
    canvas.setFillColor(IVORY)
    canvas.rect(70, 309, 171, 75, fill=1, stroke=1)
    canvas.setFillColor(PALE)
    canvas.rect(70, 384, 171, 51, fill=1, stroke=1)
    txt("SHEER / TBC", 116, 408, 8)
    txt("SATIN / SOURCE TEXT", 105, 343, 8)
    canvas.setFillColor(colors.white)
    p = canvas.beginPath()
    p.moveTo(345, 438)
    p.curveTo(350, 375, 381, 307, 421, 307)
    p.curveTo(461, 307, 492, 375, 497, 438)
    p.close()
    canvas.drawPath(p, fill=1, stroke=1)
    canvas.line(345, 438, 497, 379)
    canvas.line(497, 438, 345, 379)
    canvas.circle(421, 409, 3, fill=1, stroke=1)
    canvas.setFillColor(PALE)
    hem = canvas.beginPath()
    hem.moveTo(640, 446)
    hem.curveTo(647, 363, 626, 324, 603, 314)
    hem.curveTo(673, 277, 730, 283, 786, 314)
    hem.curveTo(749, 340, 755, 379, 761, 446)
    hem.close()
    canvas.drawPath(hem, fill=1, stroke=1)
    canvas.setStrokeColor(INK)
    block([
        "A: Sheer chest region and fine edge visible; fibre and attachment UNSEEN / TBC.",
        "B: Crossed back cords and low opening visible; joining mechanism LAB MUST CONFIRM.",
        "C: Floor-pooling hem observed; exact sweep, length and finish LAB MUST CONFIRM.",
        "PROPOSED / TBC: 1 verify materials and shapes; 2 toile/fit; 3 test sheer joins;",
        "4 test back support and cord tension; 5 assemble; 6 fit, level and finish hem.",
        "QC: coverage, shoulder fit, back opening, symmetry, drape, support, hem clearance.",
        "Original reference inset required by protocol: BLOCKED until source file is supplied.",
    ], 35, 227, 23, 8)
    canvas.showPage()

    # Plate 4 deliberately does not masquerade generated artwork as photos.
    page_head(5, PAGES[4])
    txt("ORIGINAL PHOTOGRAPH PLATE / BLOCKED", 43, H - 95, 18, True)
    block([
        "The garment slide is visible in the conversation, but no downloadable original image/PDF",
        "was attached to this experiment. Exact image bytes and native resolution are unavailable.",
        "No generated image is substituted for an original photograph on this plate.",
        "Visible slide set: isolated gown, worn front, moving/side view, worn back,",
        "large open-back detail, and close-up of the shoulder/transparent edge.",
        "Source text: hammered satin; ivory; sleeveless; boat neck; sheer chest/back;",
        "large back cut-out; floor-pooling maxi length; four white stitches are described.",
        "Please supply the slide PDF/PNG or original photographs for true source preservation,",
        "reference comparison, native-pixel audit and a protocol-compliant cover/plate.",
    ], 45, H - 142, 29, 9)
    canvas.showPage()

    # Material register fields have stable codes and explicit unknowns.
    page_head(6, PAGES[5])
    rows = [
        ("F01", "Ivory hammered satin / dress shell", "Visible sheen; source-named material", "Composition %, weight, width, stretch: LAB TBC"),
        ("F02", "Sheer upper chest/back region", "Transparency observed; structure TBC", "Fibre %, mesh/tulle identity, support: LAB TBC"),
        ("T01", "Fine ivory back cords and edging", "Position source-observed; attachment TBC", "Cord structure, width, strength: LAB TBC"),
        ("T02", "Four white stitches / source text", "Exact location and process UNSEEN / TBC", "Thread fibre, stitch length, placement: LAB TBC"),
    ]
    y = 453
    for code, name, appearance, unknown in rows:
        frame(39, y - 68, W - 78, 74, code)
        txt(name, 95, y - 15, 9, True)
        txt(appearance, 95, y - 34, 8)
        txt(unknown, 95, y - 53, 8)
        y -= 83
    block([
        "PANTONE TBC · COMPOSITION TBC - LAB / SUPPLIER TO CONFIRM.",
        "APPROXIMATE VISUAL MATCH - TO BE CONFIRMED WITH PHYSICAL SWATCH.",
        "No unverified fibre, Pantone, supplier or physical measurement is asserted.",
    ], 43, 95, 18, 8)
    canvas.showPage()

    # Supplement: generated studies only, explicitly separate from source.
    page_head(7, PAGES[6])
    image_fit(DETAIL, 28, 92, W - 56, H - 148, 7)
    txt("FRONT UPPER / PROPOSED", 61, 77, 8, True)
    txt("BACK OPENING / PROPOSED", 320, 77, 8, True)
    txt("SURFACE / VISUAL PROPOSAL", 610, 77, 8, True)
    txt("GENERATED ART · MOTIF, EDGE, LAYER & ATTACHMENT FIDELITY NOT VERIFIED", 30, 49, 7)
    canvas.showPage()

    # One back study at a smaller print size for native detail inspection.
    page_head(8, PAGES[7])
    txt("OPEN-BACK EDGE AND CORD ROUTING / VISUAL PROPOSAL", 44, H - 82, 13, True)
    image_fit(BACK_DETAIL, 45, 142, 300, 355, 8)
    frame(390, 150, 410, 340, "EVIDENCE & REVIEW")
    block([
        "OBSERVED: large rounded low opening and thin",
        "ivory cords crossing at the upper back.",
        "OBSERVED: satin begins below the open region.",
        "INFERRED / TBC: exact curve, cord spacing,",
        "edge finish and junction geometry.",
        "UNSEEN / TBC: anchoring, support, lining,",
        "stitch construction and inner face.",
        "LAB MUST CONFIRM: fit, tension, attachment,",
        "strength, comfort and transparent material.",
        "This is generated study art, not a source photo.",
    ], 405, 457, 28, 9)
    txt("Higher native detail at smaller print size; fidelity still requires original photograph bytes.", 45, 111, 8)
    canvas.save()

    with fitz.open(PDF) as pdf:
        out_of_bounds = 0
        for page in pdf:
            for b in page.get_text("dict")["blocks"]:
                if b["type"] != 0:
                    continue
                for line in b["lines"]:
                    for span in line["spans"]:
                        out_of_bounds += not page.rect.contains(fitz.Rect(span["bbox"]))
        audit = {
            "status": "EXPERIMENTAL / NOT APPROVED",
            "pdf": str(PDF),
            "pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
            "pages": len(pdf),
            "all_landscape": all(p.rect.width > p.rect.height for p in pdf),
            "cover_index_links": len(pdf[0].get_links()),
            "raster_images_by_page": [len(p.get_images()) for p in pdf],
            "text_spans_outside_page": out_of_bounds,
            "generated_asset_placements": placements,
            "original_reference_bytes_available": False,
            "original_reference_photos_embedded": 0,
            "raster_300_ppi_target_met": all(p["effective_ppi"] >= 300 for p in placements),
            "visual_fidelity_passed": False,
            "production_readiness": False,
        }
    (OUT / "RESOLUTION_AND_LAYOUT_AUDIT_v001.json").write_text(
        json.dumps(audit, indent=2) + "\n", encoding="utf-8"
    )
    return audit


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
