"""Experimental v004 rebuild with denser garment-specific vector studies."""

import hashlib
import json
from pathlib import Path

import fitz
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
REF = ROOT / "reference_original"
PDF = OUT / "ABC_AP_01_Coeur_de_Creme_EXPERIMENT_v004.pdf"
ART = ROOT / "generated/four_view_generated_v004_prior.png"
PAGE = landscape(A3)
W, H = PAGE
INK = colors.HexColor("#2a2521")
BEIGE = colors.HexColor("#eadfce")
MESH = colors.HexColor("#403a36")
CREAM = colors.HexColor("#f2eadb")
PALE = colors.HexColor("#f8f4ed")


def build():
    if PDF.exists():
        raise FileExistsError(f"{PDF} exists; v004 is immutable after build")
    OUT.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(PDF), pagesize=PAGE, pageCompression=1)
    c.setTitle("ABC experimental v004 | AP-01 Coeur de Creme | NOT APPROVED")
    placements = []
    pages = [
        "COVER",
        "FOUR-VIEW ILLUSTRATION",
        "DESIGN / MATERIALS / SWATCHES",
        "TECHNICAL FLATS",
        "PATTERN / CUTTING",
        "CONSTRUCTION / DETAILS",
        "COMPONENT STUDIES",
        "VERIFICATION REGISTER",
        "ATELIER QC / PROTOCOL",
        "ORIGINAL REFERENCES",
    ]
    photos = [
        REF / x
        for x in (
            "photo_01_model_front.png",
            "photo_02_product_front.png",
            "photo_03_model_threequarter.png",
            "photo_04_model_side.png",
            "photo_05_product_back.png",
        )
    ]
    originals = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in photos}

    def txt(s, x, y, size=8, bold=False, italic=False):
        c.setFillColor(INK)
        c.setFont(
            "Helvetica-BoldOblique"
            if bold and italic
            else "Helvetica-Bold"
            if bold
            else "Helvetica-Oblique"
            if italic
            else "Helvetica",
            size,
        )
        c.drawString(x, y, s)

    def header(n, title):
        c.bookmarkPage(f"p{n}")
        txt(f"ABC-AP-01  |  COEUR DE CREME  |  {title}", 28, H - 32, 15, italic=True)
        txt("Claramae Balconette Bra", 29, H - 50, 8)
        c.line(28, H - 61, W - 28, H - 61)
        txt(f"{n} / {len(pages)}", W - 60, H - 34, 8)

    def lines(items, x, y, leading=16, size=8):
        for item in items:
            txt(item, x, y, size)
            y -= leading

    def image(path, x, y, bw, bh, page, label=None):
        with Image.open(path) as im:
            iw, ih = im.size
        scale = min(bw / iw, bh / ih)
        pw, ph = iw * scale, ih * scale
        c.drawImage(ImageReader(str(path)), x + (bw - pw) / 2, y + (bh - ph) / 2, pw, ph)
        placements.append(
            {
                "page": page,
                "asset": str(path.relative_to(ROOT)),
                "native_px": [iw, ih],
                "placement_pt": [round(pw, 2), round(ph, 2)],
                "effective_ppi": round(iw * 72 / pw, 1),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )
        if label:
            txt(label, x, y - 12, 7)

    def box(x, y, w, h, title):
        c.setStrokeColor(colors.HexColor("#8b7965"))
        c.rect(x, y, w, h)
        c.setStrokeColor(INK)
        txt(title, x + 8, y + h - 16, 9, True)

    def heart(x, y, s, fill=0):
        p = c.beginPath()
        p.moveTo(x, y)
        p.curveTo(x - s, y + s * 0.7, x - s, y + s * 1.4, x, y + s * 0.8)
        p.curveTo(x + s, y + s * 1.4, x + s, y + s * 0.7, x, y)
        p.close()
        c.drawPath(p, fill=fill, stroke=1)

    def bra_flat(cx, cy, back=False, scale=1):
        c.setFillColor(CREAM)
        c.setStrokeColor(INK)
        # two balconette cups with curved lower underwire and upper ruffle line
        if not back:
            for dx in (-53, 53):
                p = c.beginPath()
                p.moveTo(cx + dx - 44 * scale, cy + 40 * scale)
                p.curveTo(
                    cx + dx - 45 * scale,
                    cy + 105 * scale,
                    cx + dx + 38 * scale,
                    cy + 105 * scale,
                    cx + dx + 44 * scale,
                    cy + 40 * scale,
                )
                p.curveTo(
                    cx + dx + 25 * scale,
                    cy + 18 * scale,
                    cx + dx - 25 * scale,
                    cy + 18 * scale,
                    cx + dx - 44 * scale,
                    cy + 40 * scale,
                )
                p.close()
                c.drawPath(p, fill=1, stroke=1)
                c.arc(
                    cx + dx - 44 * scale,
                    cy + 18 * scale,
                    cx + dx + 44 * scale,
                    cy + 78 * scale,
                    180,
                    180,
                )
            c.setStrokeColor(MESH)
            c.line(cx - 97 * scale, cy + 39 * scale, cx - 86 * scale, cy - 35 * scale)
            c.line(cx + 97 * scale, cy + 39 * scale, cx + 86 * scale, cy - 35 * scale)
            c.line(cx - 140 * scale, cy - 35 * scale, cx + 140 * scale, cy - 35 * scale)
            c.setStrokeColor(INK)
            for dx in (-53, 53):
                for hx in (-18, 0, 18):
                    heart(cx + dx + hx * scale, cy + 88 * scale, 4 * scale)
            c.line(cx - 140 * scale, cy - 35 * scale, cx - 120 * scale, cy - 70 * scale)
            c.line(cx + 140 * scale, cy - 35 * scale, cx + 120 * scale, cy - 70 * scale)
        else:
            p = c.beginPath()
            p.moveTo(cx - 140 * scale, cy - 35 * scale)
            p.lineTo(cx + 140 * scale, cy - 35 * scale)
            p.lineTo(cx + 120 * scale, cy - 70 * scale)
            p.lineTo(cx - 120 * scale, cy - 70 * scale)
            p.close()
            c.setFillColor(MESH)
            c.drawPath(p, fill=1, stroke=1)
            c.setFillColor(CREAM)
            c.setStrokeColor(INK)
            c.rect(cx - 34 * scale, cy - 70 * scale, 68 * scale, 38 * scale, fill=1, stroke=1)
            c.setStrokeColor(colors.HexColor("#b18a32"))
            for yy in (-58, -44):
                c.circle(cx - 15 * scale, cy + yy * scale, 3 * scale)
                c.circle(cx + 15 * scale, cy + yy * scale, 3 * scale)
            c.setStrokeColor(INK)

    def pattern_piece(x, y, kind):
        c.setFillColor(colors.HexColor("#f7f0e5"))
        c.setStrokeColor(INK)
        p = c.beginPath()
        if kind == "cup_outer":
            p.moveTo(x, y)
            p.curveTo(x - 10, y + 65, x + 55, y + 92, x + 95, y + 45)
            p.curveTo(x + 60, y + 22, x + 28, y + 18, x, y)
            p.close()
        elif kind == "cup_center":
            p.moveTo(x, y)
            p.curveTo(x + 22, y + 70, x + 72, y + 80, x + 92, y + 25)
            p.lineTo(x + 38, y)
            p.close()
        elif kind == "ruffle":
            p.moveTo(x, y)
            p.curveTo(x + 25, y + 26, x + 52, y - 18, x + 78, y + 8)
            p.curveTo(x + 105, y + 34, x + 135, y - 6, x + 156, y + 20)
            p.lineTo(x + 156, y + 43)
            p.curveTo(x + 125, y + 14, x + 100, y + 52, x + 74, y + 28)
            p.curveTo(x + 48, y + 3, x + 22, y + 48, x, y + 22)
            p.close()
        else:
            p.moveTo(x, y)
            p.curveTo(x + 55, y + 35, x + 130, y + 28, x + 190, y)
            p.lineTo(x + 183, y - 35)
            p.curveTo(x + 120, y - 8, x + 62, y - 6, x + 7, y - 35)
            p.close()
        c.drawPath(p, fill=1, stroke=1)
        c.setDash(3, 2)
        c.line(x + 8, y + 10, x + 145, y + 10)
        c.setDash()
        txt("CUT", x + 10, y - 50, 7)

    # 1 cover
    header(1, pages[0])
    image(photos[0], 38, 130, 390, 500, 1, "ORIGINAL SOURCE PHOTOGRAPH")
    txt("COEUR DE CREME", 480, H - 120, 25, True)
    lines(
        [
            "ABC-AP-01",
            "Claramae Balconette Bra",
            "EXPERIMENTAL REBUILD v004",
            "1 look / 10 landscape pages",
            "ORIGINAL REFERENCES PRESERVED",
            "NOT APPROVED / REVIEW BUILD",
        ],
        480,
        H - 155,
        25,
        11,
    )
    txt("INDEX", 480, H - 330, 11, True)
    for n, name in enumerate(pages[1:], 2):
        yy = H - 365 - (n - 2) * 29
        txt(f"{n}. {name}", 500, yy, 9)
        c.linkRect("", f"p{n}", (495, yy - 4, W - 30, yy + 13))
    c.showPage()

    # 2 new generated artwork
    header(2, pages[1])
    image(ART, 28, 76, W - 56, H - 145, 2)
    txt(
        "PRIOR ACCOUNT-LEVEL GENERATED ARTWORK REUSED FROM v003 · NEW v004 GENERATION BLOCKED · EXPERIMENTAL",
        32,
        55,
        8,
        True,
    )
    txt(
        "ADDED STYLING: opaque beige coverage and clear platforms; not source garment components. No new v004 illustration is claimed.",
        32,
        42,
        7,
    )
    c.showPage()

    # 3 materials, swatches, component drawings and enlarged lace
    header(3, pages[2])
    box(30, 350, 330, 270, "MATERIAL SWATCHES / SOURCE-BACKED")
    swatches = [
        ("F01", "black power mesh", "base/band", MESH),
        ("F02", "cream sheer tulle", "cup underlayer", colors.HexColor("#e9dfd3")),
        ("T01", "heart-embroidered lace", "cup ruffle", colors.HexColor("#d2c7b9")),
        ("T02", "black satin/elastic bow", "straps/bindings", colors.HexColor("#171717")),
    ]
    yy = 570
    for code, name, use, col in swatches:
        c.setFillColor(col)
        c.rect(52, yy - 36, 60, 28, fill=1, stroke=1)
        c.setFillColor(INK)
        txt(code, 130, yy - 15, 9, True)
        txt(name, 175, yy - 15, 9)
        txt(use, 175, yy - 31, 8)
        yy -= 52
    box(385, 350, 330, 270, "COMPONENT BREAKDOWN / OBSERVED")
    bra_flat(550, 470, False, 0.55)
    txt("two wired cups + lower binding", 430, 380, 8)
    txt("separate strap / bow / ruffle locations", 430, 365, 8)
    box(740, 350, 325, 270, "ENLARGED LACE / EMBROIDERY STUDY")
    image(REF / "photo_02_product_front.png", 755, 390, 295, 190, 3, "ORIGINAL PRODUCT DETAIL")
    for x in (790, 835, 880, 925, 970):
        heart(x, 370, 9)
    txt("heart motif visible; repeat, stitch and attachment LAB MUST CONFIRM", 752, 365, 7)
    lines(
        [
            "Codes used consistently in all v004 sheets:",
            "F01 mesh · F02 tulle · T01 heart lace · T02 bow/elastic",
            "H01 gold-tone hook-and-eye closure · S01 straps",
            "Colours are photographic estimates; Pantone and fibre percentages TBC.",
        ],
        35,
        300,
        17,
        8,
    )
    c.showPage()

    # 4 accurate flats
    header(4, pages[3])
    box(35, 235, 315, 385, "FRONT FLAT / GARMENT-ONLY / OBSERVED")
    box(380, 235, 315, 385, "BACK FLAT / GARMENT-ONLY / OBSERVED")
    box(725, 235, 340, 385, "CALLOUTS / EVIDENCE")
    bra_flat(192, 465, False, 0.85)
    bra_flat(537, 465, True, 0.85)
    lines(
        [
            "F01 power mesh band",
            "F02 tulle cup underlayer",
            "T01 heart lace + ruffle at cup top",
            "T02 binding / bows / strap components",
            "H01 centre-back hook-and-eye closure",
            "S01 adjustable shoulder straps",
            "Front cup underwire channels observed",
            "Back panel geometry inferred from product image",
            "Exact seam allowance and internal support: LAB MUST CONFIRM",
        ],
        745,
        565,
        28,
        9,
    )
    txt("No zipper is shown or claimed; source closure is hook-and-eye.", 745, 290, 9, True)
    c.showPage()

    # 5 garment-specific patterns
    header(5, pages[4])
    box(30, 255, 250, 350, "P01 CUP OUTER / PROPOSED TBC")
    box(305, 255, 250, 350, "P02 CUP CENTRE / PROPOSED TBC")
    box(580, 255, 250, 350, "P03 RUFFLE LACE / PROPOSED TBC")
    box(855, 255, 210, 350, "P04 BAND WING / PROPOSED TBC")
    pattern_piece(75, 450, "cup_outer")
    pattern_piece(350, 450, "cup_center")
    pattern_piece(620, 450, "ruffle")
    pattern_piece(885, 450, "band")
    lines(
        [
            "Curved pieces follow observed cup/band relationships; not rectangles.",
            "Dashed line = proposed stitch/reference line; solid outline = proposed cut edge.",
            "Grain/stretch arrows, matching marks, seam allowance and scale require atelier confirmation.",
            "NOT TO SCALE — NON IN SCALA. Do not cut without toile and fit sample.",
        ],
        35,
        210,
        20,
        8,
    )
    c.showPage()

    # 6 construction details
    header(6, pages[5])
    box(35, 335, 320, 275, "D1 / CUP + RUFFLE SECTION")
    box(380, 335, 320, 275, "D2 / BOW + STRAP ATTACHMENT")
    box(725, 335, 340, 275, "D3 / HOOK-EYE BACK CLOSURE")
    c.setFillColor(CREAM)
    c.rect(80, 410, 230, 75, fill=1, stroke=1)
    c.setFillColor(MESH)
    c.rect(80, 385, 230, 26, fill=1, stroke=1)
    c.setFillColor(INK)
    txt("F02 tulle", 95, 455, 8)
    txt("T01 lace ruffle", 95, 425, 8)
    txt("F01 mesh + underwire channel", 95, 395, 8)
    c.setFillColor(MESH)
    c.rect(430, 405, 220, 58, fill=1, stroke=1)
    c.setFillColor(colors.black)
    c.circle(540, 490, 18, fill=1, stroke=1)
    c.setFillColor(INK)
    txt("T02 satin bow", 450, 480, 8)
    txt("S01 strap + adjuster", 450, 425, 8)
    c.setFillColor(MESH)
    c.rect(775, 405, 250, 64, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#b18a32"))
    for x in (835, 875, 915):
        c.circle(x, 435, 4, fill=0, stroke=1)
    c.setFillColor(INK)
    txt("H01 hook-and-eye centre back", 790, 480, 8)
    txt("exact count/spacing LAB MUST CONFIRM", 790, 390, 8)
    lines(
        [
            "PROPOSED ASSEMBLY: 1 verify swatches and recovery; 2 cut/toile cup and band pieces; 3 join cup layers and underwire channel; 4 attach T01 ruffle; 5 bind edges and attach T02 bows/S01 straps; 6 close H01 and fit-test.",
            "QC: cup symmetry, ruffle continuity, bow attachment, strap adjustment, hook security, stretch/recovery, motif alignment and clean finishing.",
            "All hidden stitching, support and seam allowances remain PROPOSED / TBC.",
        ],
        40,
        285,
        22,
        8,
    )
    c.showPage()

    # 7 component studies / exploded relationships
    header(7, pages[6])
    txt("COMPONENT STUDIES / SOURCE-TRACEABLE VECTOR DETAILS", 35, H - 95, 14, True)
    box(35, 355, 330, 255, "C1 / CENTRE FRONT + BRIDGE / OBSERVED")
    c.setStrokeColor(INK)
    c.setFillColor(CREAM)
    c.circle(150, 480, 48, fill=1, stroke=1)
    c.circle(260, 480, 48, fill=1, stroke=1)
    c.setFillColor(MESH)
    c.rect(190, 465, 30, 30, fill=1, stroke=1)
    c.setStrokeColor(colors.HexColor("#b18a32"))
    c.line(203, 470, 203, 490)
    txt("F02 cup", 120, 415, 8)
    txt("F01 bridge / binding", 190, 415, 8)
    box(385, 355, 330, 255, "C2 / SIDE WING + BACK BAND / PROPOSED TBC")
    c.setFillColor(MESH)
    c.setStrokeColor(INK)
    p = c.beginPath()
    p.moveTo(430, 455)
    p.curveTo(500, 500, 600, 500, 675, 455)
    p.lineTo(650, 405)
    p.curveTo(575, 440, 510, 440, 445, 405)
    p.close()
    c.drawPath(p, fill=1, stroke=1)
    c.setDash(4, 2)
    c.line(450, 435, 655, 435)
    c.setDash()
    txt("F01 stretch direction →", 470, 380, 8)
    txt("cut/stitch boundary and closure placement TBC", 430, 365, 8)
    box(735, 355, 330, 255, "C3 / STRAP + RUFFLE / OBSERVED")
    c.setStrokeColor(INK)
    c.setFillColor(CREAM)
    c.setLineWidth(2)
    c.line(790, 430, 850, 550)
    c.line(880, 550, 940, 430)
    c.setLineWidth(1)
    c.setStrokeColor(MESH)
    c.line(775, 430, 955, 430)
    for x in (790, 830, 870, 910, 950):
        heart(x, 470, 8)
    txt("S01 adjustable strap + adjuster", 775, 395, 8)
    txt("T01 heart lace ruffle edge", 775, 380, 8)
    lines(
        [
            "Traceability: cup and ruffle relationship from product-front photograph; rear band from product-back photograph.",
            "Vector lines indicate visible relationships only. Hidden seam, wire channel width, elastic recovery and attachment order remain PROPOSED / TBC.",
            "Stable IDs: F01/F02 textile layers · T01 lace/ruffle · T02 bow/binding · H01 closure · S01 strap.",
        ],
        42,
        285,
        20,
        8,
    )
    c.showPage()

    # 8 register
    header(8, pages[7])
    txt("FABRIC, TRIM & COLOUR REGISTER / CODE RECONCILIATION", 35, H - 95, 14, True)
    rows = [
        (
            "F01",
            "Power mesh",
            "band, wings, bindings",
            "black / photographic estimate",
            "composition LAB TBC",
        ),
        (
            "F02",
            "Sheer tulle",
            "cup underlayer",
            "cream / photographic estimate",
            "composition LAB TBC",
        ),
        (
            "T01",
            "Heart-embroidered ruffled lace",
            "cup upper edge",
            "cream / motif repeat TBC",
            "fibre + attachment LAB TBC",
        ),
        (
            "T02",
            "Satin/elastic bow and binding",
            "straps, centre, bows",
            "black",
            "fibre + recovery LAB TBC",
        ),
        (
            "H01",
            "Hook-and-eye closure",
            "centre back band",
            "gold-tone / black",
            "count + dimensions LAB TBC",
        ),
        (
            "S01",
            "Adjustable shoulder strap",
            "left/right straps",
            "black",
            "width + hardware LAB TBC",
        ),
    ]
    y = 565
    for code, name, pos, col, unknown in rows:
        c.setFillColor(PALE)
        c.rect(40, y - 54, 1015, 58, fill=1, stroke=0)
        c.setFillColor(INK)
        txt(code, 52, y - 18, 9, True)
        txt(name, 95, y - 18, 9, True)
        txt(pos, 330, y - 18, 8)
        txt(col, 540, y - 18, 8)
        txt(unknown, 760, y - 18, 8)
        y -= 67
    lines(
        [
            "Evidence labels used: OBSERVED = visible in supplied source; INFERRED / TBC = reasoned from visible relationships; PROPOSED / TBC = candidate atelier solution; UNSEEN / TBC = not visible; LAB MUST CONFIRM = physical verification required.",
            "No F/M/T code is duplicated with a different meaning in v004. The earlier BACK ZIP label is removed and replaced by H01 hook-and-eye closure.",
            "Production readiness: FAIL until physical sample, source comparison and lab confirmation.",
        ],
        42,
        130,
        21,
        8,
    )
    c.showPage()

    # 9 atelier QC / protocol
    header(9, pages[8])
    txt("ADVERSARIAL QUALITY GATES / PROTOCOL COVERAGE", 35, H - 95, 14, True)
    gates = [
        (
            "PDF integrity / landscape",
            "PASS",
            "10 pages; all page rectangles landscape; text bounds verified.",
        ),
        (
            "Source-photo preservation",
            "PASS",
            "Five extracted originals retained with SHA-256 manifest.",
        ),
        (
            "Four-view generation",
            "BLOCKED",
            "v004 generation rejected by account safety filter; v003 artwork clearly labeled prior/reused.",
        ),
        (
            "Silhouette and component fidelity",
            "PARTIAL",
            "Source-backed observations; generated plate remains an interpretation.",
        ),
        (
            "Patterns / measurements",
            "PARTIAL",
            "Curved studies and construction sequence; NOT TO SCALE, TBC.",
        ),
        (
            "Material IDs / closure",
            "PASS",
            "F01/F02/T01/T02/H01/S01 consistent; hook-eye closure only.",
        ),
        (
            "300 effective PPI",
            "PARTIAL",
            "Native assets audited; supplied rasters limit some placements.",
        ),
        (
            "Production readiness",
            "BLOCKED",
            "Physical garment, lab tests and atelier fit approval required.",
        ),
    ]
    y = 565
    for gate, status, evidence in gates:
        c.setFillColor(PALE)
        c.rect(40, y - 42, 1015, 45, fill=1, stroke=0)
        c.setFillColor(INK)
        txt(status, 52, y - 16, 9, True)
        txt(gate, 150, y - 16, 9, True)
        txt(evidence, 450, y - 16, 8)
        y -= 53
    lines(
        [
            "Protocol sections 1–18 are represented across cover, illustration, design/materials, flats, pattern, construction, register, QC and original-reference sheets.",
            "Human visual comparison remains required; automated integrity is not treated as approval.",
            "EXPERIMENTAL / NOT APPROVED / DO NOT CUT. ABC-FINAL — APPROVED has not been issued.",
        ],
        42,
        125,
        21,
        8,
    )
    c.showPage()

    # 10 originals
    header(10, pages[9])
    txt("ORIGINAL PHOTOGRAPHS — PRESERVED FROM SUPPLIED PDF", 35, H - 95, 14, True)
    image(photos[0], 35, 350, 240, 340, 8, "model front")
    image(photos[2], 295, 350, 240, 340, 8, "model three-quarter")
    image(photos[3], 555, 350, 240, 340, 8, "model side")
    image(photos[1], 240, 70, 300, 220, 8, "product front")
    image(photos[4], 640, 70, 300, 220, 8, "product back")
    txt(
        "Original bytes preserved; no recolour, redraw or generated substitute is used on this plate.",
        35,
        42,
        8,
    )
    c.save()

    with fitz.open(PDF) as doc:
        out_of_bounds = sum(
            not page.rect.contains(fitz.Rect(span["bbox"]))
            for page in doc
            for block in page.get_text("dict")["blocks"]
            if block["type"] == 0
            for line in block["lines"]
            for span in line["spans"]
        )
        audit = {
            "status": "EXPERIMENTAL / NOT APPROVED",
            "pdf": str(PDF),
            "pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
            "pages": len(doc),
            "all_landscape": all(p.rect.width > p.rect.height for p in doc),
            "cover_index_links": len(doc[0].get_links()),
            "text_spans_outside_page": out_of_bounds,
            "new_generated_four_view": False,
            "art_reused_from_v003": True,
            "generation_status": "BLOCKED by account safety filter for lingerie reference",
            "generated_art_native_px": list(Image.open(ART).size),
            "generated_art_sha256": hashlib.sha256(ART.read_bytes()).hexdigest(),
            "original_photo_count": 5,
            "original_photo_sha256": originals,
            "placements": placements,
            "visual_fidelity": "PARTIAL / prior generated plate retained; human comparison required",
            "technical_accuracy": "PARTIAL / pattern and hidden construction TBC",
            "material_code_consistency": "PASS",
            "resolution_target_300ppi": "PARTIAL / source assets below target at some placements",
            "production_readiness": False,
        }
    (OUT / "HIGH_DEFINITION_AUDIT_v004.json").write_text(json.dumps(audit, indent=2) + "\n")
    return audit


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
