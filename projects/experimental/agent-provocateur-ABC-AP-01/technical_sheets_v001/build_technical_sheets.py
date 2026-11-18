"""Four-sheet technical-detail review build for AP-01.

This is intentionally separate from the v001-v004 dossiers. It is a review
artifact, not a production block and not a permanent workflow change.
"""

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
PDF = OUT / "ABC_AP_01_TECHNICAL_SHEETS_REVIEW_v001.pdf"
PAGE = landscape(A3)
W, H = PAGE
INK = colors.HexColor("#292522")
MESH = colors.HexColor("#403a36")
CREAM = colors.HexColor("#efe5d4")
LACE = colors.HexColor("#d0c4b4")
PALE = colors.HexColor("#f7f2ea")
GOLD = colors.HexColor("#aa8033")


def build():
    if PDF.exists():
        raise FileExistsError(f"{PDF} exists; review artifact is immutable")
    OUT.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(PDF), pagesize=PAGE, pageCompression=1)
    c.setTitle("ABC-AP-01 technical sheets review v001 | EXPERIMENTAL")
    placements = []
    photos = {
        name: REF / name
        for name in (
            "photo_01_model_front.png",
            "photo_02_product_front.png",
            "photo_03_model_threequarter.png",
            "photo_04_model_side.png",
            "photo_05_product_back.png",
        )
    }

    def font(size=8, bold=False, italic=False):
        return (
            "Helvetica-BoldOblique"
            if bold and italic
            else "Helvetica-Bold"
            if bold
            else "Helvetica-Oblique"
            if italic
            else "Helvetica"
        )

    def txt(s, x, y, size=8, bold=False, italic=False):
        c.setFillColor(INK)
        c.setFont(font(size, bold, italic), size)
        c.drawString(x, y, s)

    def lines(items, x, y, lead=15, size=8):
        for item in items:
            txt(item, x, y, size)
            y -= lead

    def header(n, title):
        txt(f"ABC-AP-01  |  COEUR DE CREME  |  {title}", 28, H - 32, 15, italic=True)
        txt(
            "Claramae Balconette Bra · TECHNICAL DETAIL REVIEW · EXPERIMENTAL / NOT APPROVED",
            29,
            H - 50,
            8,
        )
        c.line(28, H - 61, W - 28, H - 61)
        txt(f"{n} / 4", W - 60, H - 34, 8)

    def box(x, y, w, h, title):
        c.setStrokeColor(colors.HexColor("#8b7965"))
        c.rect(x, y, w, h)
        c.setStrokeColor(INK)
        txt(title, x + 8, y + h - 16, 9, True)

    def photo(path, x, y, bw, bh, label):
        with Image.open(path) as im:
            iw, ih = im.size
        scale = min(bw / iw, bh / ih)
        pw, ph = iw * scale, ih * scale
        c.drawImage(ImageReader(str(path)), x + (bw - pw) / 2, y + (bh - ph) / 2, pw, ph)
        placements.append(
            {
                "asset": path.name,
                "native_px": [iw, ih],
                "placement_pt": [round(pw, 2), round(ph, 2)],
                "effective_ppi": round(iw * 72 / pw, 1),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )
        txt(label, x, y - 12, 7)

    def heart(x, y, s):
        p = c.beginPath()
        p.moveTo(x, y)
        p.curveTo(x - s, y + s * 0.7, x - s, y + s * 1.35, x, y + s * 0.8)
        p.curveTo(x + s, y + s * 1.35, x + s, y + s * 0.7, x, y)
        p.close()
        c.drawPath(p, fill=0, stroke=1)

    def flat(cx, cy, scale=1, back=False, color=True):
        c.setStrokeColor(INK)
        c.setFillColor(MESH if back else CREAM)
        if not back:
            for dx in (-62, 62):
                p = c.beginPath()
                p.moveTo(cx + dx - 52 * scale, cy + 42 * scale)
                p.curveTo(
                    cx + dx - 50 * scale,
                    cy + 118 * scale,
                    cx + dx + 46 * scale,
                    cy + 118 * scale,
                    cx + dx + 52 * scale,
                    cy + 42 * scale,
                )
                p.curveTo(
                    cx + dx + 28 * scale,
                    cy + 14 * scale,
                    cx + dx - 28 * scale,
                    cy + 14 * scale,
                    cx + dx - 52 * scale,
                    cy + 42 * scale,
                )
                p.close()
                c.drawPath(p, fill=1, stroke=1)
                c.arc(
                    cx + dx - 52 * scale,
                    cy + 15 * scale,
                    cx + dx + 52 * scale,
                    cy + 82 * scale,
                    180,
                    180,
                )
                c.setStrokeColor(GOLD)
                for hx in (-24, 0, 24):
                    heart(cx + dx + hx * scale, cy + 98 * scale, 6 * scale)
                c.setStrokeColor(INK)
            c.setStrokeColor(MESH)
            c.line(cx - 115 * scale, cy + 43 * scale, cx - 96 * scale, cy - 42 * scale)
            c.line(cx + 115 * scale, cy + 43 * scale, cx + 96 * scale, cy - 42 * scale)
            c.line(cx - 160 * scale, cy - 42 * scale, cx + 160 * scale, cy - 42 * scale)
            c.setStrokeColor(INK)
            c.line(cx - 160 * scale, cy - 42 * scale, cx - 140 * scale, cy - 78 * scale)
            c.line(cx + 160 * scale, cy - 42 * scale, cx + 140 * scale, cy - 78 * scale)
        else:
            p = c.beginPath()
            p.moveTo(cx - 160 * scale, cy - 42 * scale)
            p.lineTo(cx + 160 * scale, cy - 42 * scale)
            p.lineTo(cx + 138 * scale, cy - 78 * scale)
            p.lineTo(cx - 138 * scale, cy - 78 * scale)
            p.close()
            c.drawPath(p, fill=1, stroke=1)
            c.setFillColor(CREAM)
            c.rect(cx - 36 * scale, cy - 78 * scale, 72 * scale, 38 * scale, fill=1, stroke=1)
            c.setStrokeColor(GOLD)
            for yy in (-66, -52):
                c.circle(cx - 15 * scale, cy + yy * scale, 3.5 * scale)
                c.circle(cx + 15 * scale, cy + yy * scale, 3.5 * scale)
        c.setStrokeColor(INK)

    def arrow(x1, y1, x2, y2, label):
        c.line(x1, y1, x2, y2)
        c.line(x2, y2, x2 - 5, y2 + 3)
        c.line(x2, y2, x2 - 5, y2 - 3)
        txt(label, x1, y1 + 7, 7)

    # 1 color flats
    header(1, "COLOR FLATS / FRONT + BACK")
    box(35, 150, 500, 500, "OBSERVED COLOR FLAT · FRONT")
    box(565, 150, 500, 500, "OBSERVED COLOR FLAT · BACK")
    flat(285, 430, 1.15, False)
    flat(815, 430, 1.15, True)
    arrow(95, 565, 175, 525, "T01 heart-embroidered lace / ruffle edge")
    arrow(95, 250, 200, 370, "F01 mesh band + lower binding")
    arrow(965, 560, 875, 500, "H01 centre-back hook-and-eye")
    arrow(965, 260, 875, 370, "F01 back band / wing")
    lines(
        [
            "Source basis: product-front and product-back photographs.",
            "Colour is photographic estimate; fibre, stretch and dimensions are PROPOSED / TBC.",
            "Flat is garment-specific relationship study, not a production block.",
        ],
        45,
        105,
        17,
        8,
    )
    c.showPage()

    # 2 stitch callouts
    header(2, "STITCHING CALLOUTS / FRONT + BACK")
    box(35, 160, 490, 470, "FRONT STITCH MAP · PROPOSED / TBC")
    box(555, 160, 510, 470, "BACK STITCH MAP · OBSERVED + PROPOSED / TBC")
    flat(275, 435, 0.95, False)
    flat(810, 435, 0.95, True)
    c.setDash(4, 2)
    c.setStrokeColor(GOLD)
    for x in (205, 345):
        c.arc(x - 45, 425, x + 45, 500, 180, 180)
    c.setDash()
    c.setStrokeColor(INK)
    arrow(80, 585, 190, 480, "S01 strap attachment / bartack TBC")
    arrow(80, 250, 205, 395, "underwire-channel stitch line TBC")
    arrow(470, 585, 360, 525, "T01 ruffle gathering / stitch density TBC")
    arrow(620, 585, 800, 490, "H01 hook tape seam / stitch length TBC")
    arrow(620, 250, 800, 400, "F01 wing joining seam / recovery TBC")
    arrow(1010, 250, 870, 360, "binding turn-under / edge finish TBC")
    lines(
        [
            "Line key: solid = visible boundary; gold dashed = proposed stitch/reference line.",
            "No stitch class, SPI, seam allowance or bartack dimensions are verified from photographs.",
            "LAB MUST CONFIRM with physical sample and sewing test.",
        ],
        45,
        105,
        17,
        8,
    )
    c.showPage()

    # 3 component callouts
    header(3, "FABRIC + TRIM CALLOUTS / COMPONENT LINKAGE")
    box(35, 330, 330, 290, "SOURCE DETAIL / PRODUCT FRONT")
    photo(photos["photo_02_product_front.png"], 55, 365, 290, 220, "source photograph · OBSERVED")
    box(385, 330, 330, 290, "EXPLODED COMPONENT RELATIONSHIPS")
    c.setFillColor(CREAM)
    c.circle(465, 490, 42, fill=1, stroke=1)
    c.circle(570, 490, 42, fill=1, stroke=1)
    c.setFillColor(MESH)
    c.rect(505, 477, 25, 26, fill=1, stroke=1)
    c.setStrokeColor(GOLD)
    for x in (445, 465, 485, 550, 570, 590):
        heart(x, 550, 5)
    c.setStrokeColor(INK)
    c.setFillColor(MESH)
    p = c.beginPath()
    p.moveTo(430, 405)
    p.curveTo(500, 445, 600, 445, 670, 405)
    p.lineTo(655, 375)
    p.curveTo(580, 410, 515, 410, 445, 375)
    p.close()
    c.drawPath(p, fill=1, stroke=1)
    txt("F02 cups", 435, 430, 8)
    txt("T01 ruffle", 520, 555, 8)
    txt("F01 band / wing", 515, 355, 8)
    txt("H01 centre bridge/closure relationship TBC", 420, 340, 7)
    box(735, 330, 330, 290, "CALLOUT REGISTER")
    lines(
        [
            "F01 · black power mesh · band/wings/binding",
            "F02 · cream tulle · cup underlayer",
            "T01 · heart-embroidered lace · cup edge/ruffle",
            "T02 · satin/elastic bow · strap/binding accents",
            "H01 · hook-and-eye · centre-back closure",
            "S01 · adjustable strap + adjuster",
            "Every fibre, width, recovery and attachment depth: LAB MUST CONFIRM.",
        ],
        755,
        565,
        25,
        8,
    )
    lines(
        [
            "Source linkage: product front = cup/ruffle; product back = closure/band; model views = strap and side relationships."
        ],
        45,
        270,
        17,
        8,
    )
    c.showPage()

    # 4 swatches/hardware/stitches/dimensions
    header(4, "SWATCHES / HARDWARE / STITCH SAMPLES / DIMENSION REGISTER")
    box(35, 350, 300, 270, "MATERIAL SWATCHES · PHOTOGRAPHIC ESTIMATE")
    sw = [
        ("F01", MESH, "power mesh"),
        ("F02", CREAM, "sheer tulle"),
        ("T01", LACE, "heart lace"),
        ("T02", colors.black, "satin/elastic"),
    ]
    y = 555
    for code, col, name in sw:
        c.setFillColor(col)
        c.rect(55, y - 32, 70, 25, fill=1, stroke=1)
        c.setFillColor(INK)
        txt(code, 145, y - 17, 9, True)
        txt(name, 185, y - 17, 8)
        y -= 48
    box(365, 350, 330, 270, "HARDWARE + STITCH SAMPLES · PROPOSED")
    c.setStrokeColor(GOLD)
    for yy in (540, 500, 460):
        c.line(410, yy, 620, yy)
        txt("lockstitch / zigzag / bartack · TBC", 420, yy + 7, 7)
    for x in (450, 500, 550, 600):
        c.circle(x, 405, 6, fill=0, stroke=1)
    txt("H01 hook/eye pitch and count TBC", 410, 380, 8)
    txt("S01 adjuster finish / gauge TBC", 410, 365, 8)
    box(725, 350, 340, 270, "DIMENSION + QC REGISTER")
    lines(
        [
            "P01 cup outer: geometry TBC / NOT TO SCALE",
            "P02 cup centre: geometry TBC / NOT TO SCALE",
            "P03 ruffle: repeat and gathering ratio TBC",
            "P04 band wing: stretch direction TBC",
            "A01 strap width: LAB MUST CONFIRM",
            "A02 underwire channel: gauge/length TBC",
            "No verified measurements are invented.",
        ],
        745,
        555,
        25,
        8,
    )
    lines(
        [
            "Benchmark image status: NOT AVAILABLE AS A LOCAL ATTACHMENT FOR DIRECT COMPARISON.",
            "These four sheets follow the requested four-sheet benchmark structure; approval requires review against the uploaded benchmark image.",
        ],
        45,
        285,
        18,
        8,
    )
    c.save()

    with fitz.open(PDF) as doc:
        outside = sum(
            not page.rect.contains(fitz.Rect(span["bbox"]))
            for page in doc
            for block in page.get_text("dict")["blocks"]
            if block["type"] == 0
            for line in block["lines"]
            for span in line["spans"]
        )
        audit = {
            "status": "EXPERIMENTAL / REVIEW ONLY",
            "pdf": str(PDF),
            "pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
            "pages": len(doc),
            "all_landscape": all(p.rect.width > p.rect.height for p in doc),
            "text_spans_outside_page": outside,
            "benchmark_asset_available": False,
            "benchmark_comparison": "BLOCKED until benchmark image is available locally",
            "original_photo_count": len(photos),
            "placements": placements,
            "production_ready": False,
        }
    (OUT / "TECHNICAL_SHEETS_AUDIT_v001.json").write_text(json.dumps(audit, indent=2) + "\n")
    return audit


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
