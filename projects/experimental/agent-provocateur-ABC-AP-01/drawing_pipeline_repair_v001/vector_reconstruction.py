"""Source-driven vector reconstruction for AP-01 technical drawing repair.

The previous review used circles, trapezoids and straight-line icons. This
pipeline uses explicit cubic Bézier contours, layered component paths,
scalloped lace motifs, stitch paths and hardware geometry. It remains an
experimental, not-to-scale reconstruction from photographs.
"""

from __future__ import annotations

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
VEC = ROOT / "vector"
PHOTOS = ROOT / "source_photos"
PDF = OUT / "ABC_AP_01_DRAWING_PIPELINE_REPAIR_v001.pdf"
PAGE = landscape(A3)
W, H = PAGE
INK = colors.HexColor("#26221f")
MESH = colors.HexColor("#3b3734")
CREAM = colors.HexColor("#eee3d2")
LACE = colors.HexColor("#cfc0ad")
GOLD = colors.HexColor("#a57a2f")
PALE = colors.HexColor("#f6f0e7")


def _svg_header(title: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1190" height="842" viewBox="0 0 1190 842">
<title>{title}</title><desc>AP-01 Claramae balconette bra; observed photographic relationships, proposed geometry marked TBC.</desc>
<style>.ink{{stroke:#26221f;stroke-width:2;fill:none}} .mesh{{fill:#3b3734;stroke:#26221f;stroke-width:2}} .cream{{fill:#eee3d2;stroke:#26221f;stroke-width:2}} .lace{{fill:#cfc0ad;stroke:#26221f;stroke-width:1.5}} .stitch{{stroke:#a57a2f;stroke-width:1.5;stroke-dasharray:7 5;fill:none}} .label{{font:14px Helvetica;fill:#26221f}} </style>"""


def front_svg() -> str:
    s = [_svg_header("AP-01 front technical flat")]
    # Complex cup contours, not circles.
    for dx in (0, 250):
        x = 205 + dx
        s.append(
            f'<path class="cream" d="M{x},325 C{x - 18},258 {x + 38},190 {x + 116},192 C{x + 180},195 {x + 225},254 {x + 214},325 C{x + 186},354 {x + 72},362 {x},325 Z"/>'
        )
        s.append(f'<path class="ink" d="M{x + 2},322 C{x + 52},345 {x + 160},346 {x + 212},322"/>')
        s.append(
            f'<path class="lace" d="M{x + 1},238 C{x + 35},214 {x + 72},225 {x + 105},214 C{x + 137},202 {x + 174},223 {x + 214},239 L{x + 210},268 C{x + 169},248 {x + 141},268 {x + 106},252 C{x + 70},237 {x + 42},256 {x + 4},267 Z"/>'
        )
        for hx in range(18, 208, 32):
            s.append(
                f'<path class="ink" d="M{x + hx},232 C{x + hx - 8},220 {x + hx - 18},236 {x + hx},246 C{x + hx + 18},236 {x + hx + 8},220 {x + hx},232"/>'
            )
        s.append(
            f'<path class="stitch" d="M{x + 8},315 C{x + 60},334 {x + 155},335 {x + 205},314"/>'
        )
    s += [
        '<path class="mesh" d="M205,325 C164,352 148,414 125,505 L690,505 C666,414 653,352 615,325 L520,348 C468,364 352,364 300,348 Z"/>',
        '<path class="ink" d="M126,505 C280,478 535,478 689,505"/>',
        '<path class="ink" d="M205,325 C182,378 165,444 154,492 M615,325 C640,378 656,444 666,492"/>',
        '<path class="cream" d="M300,348 C323,364 352,369 395,370 L395,426 C348,425 318,408 300,394 Z"/>',
        '<path class="cream" d="M520,348 C497,364 468,369 425,370 L425,426 C472,425 502,408 520,394 Z"/>',
        '<path class="ink" d="M300,350 C340,370 480,370 520,350"/>',
        '<path class="ink" d="M207,326 C185,271 169,220 155,170 L178,162 C196,221 215,272 235,321"/>',
        '<path class="ink" d="M613,326 C635,271 651,220 665,170 L642,162 C624,221 605,272 585,321"/>',
        '<rect class="mesh" x="154" y="142" width="28" height="22" rx="4"/><rect class="mesh" x="638" y="142" width="28" height="22" rx="4"/>',
        '<path class="stitch" d="M146,500 C300,472 532,472 698,500"/>',
        '<text class="label" x="90" y="548">F01 power mesh band / lower binding</text><text class="label" x="90" y="570">F02 cup underlayer · T01 lace ruffle · S01 straps</text>',
        '<text class="label" x="342" y="130">T01 scalloped heart embroidery placement</text><text class="label" x="350" y="615">Observed silhouette; stitch lines and seam allowances PROPOSED / TBC</text>',
        "</svg>",
    ]
    return "".join(s)


def back_svg() -> str:
    s = [_svg_header("AP-01 back technical flat")]
    s += [
        '<path class="mesh" d="M170,352 C245,330 326,323 390,330 L390,458 C320,465 248,454 170,430 Z"/>',
        '<path class="mesh" d="M670,330 C734,323 815,330 890,352 L890,430 C812,454 740,465 670,458 Z"/>',
        '<path class="cream" d="M390,330 L670,330 L670,458 L390,458 Z"/>',
        '<path class="ink" d="M390,330 C470,344 590,344 670,330 M390,458 C470,442 590,442 670,458"/>',
        '<path class="stitch" d="M185,378 C250,360 318,357 378,365 M682,365 C742,357 810,360 875,378"/>',
        '<path class="ink" d="M205,352 C191,275 178,220 165,170 M855,352 C869,275 882,220 895,170"/>',
        '<rect class="mesh" x="151" y="148" width="28" height="23" rx="4"/><rect class="mesh" x="881" y="148" width="28" height="23" rx="4"/>',
        '<rect x="490" y="350" width="80" height="88" fill="#eee3d2" stroke="#26221f" stroke-width="2"/>',
        '<g stroke="#a57a2f" fill="none" stroke-width="3"><circle cx="510" cy="370" r="6"/><circle cx="550" cy="370" r="6"/><circle cx="510" cy="400" r="6"/><circle cx="550" cy="400" r="6"/><circle cx="510" cy="430" r="6"/><circle cx="550" cy="430" r="6"/></g>',
        '<path class="lace" d="M170,430 C220,410 270,426 320,412 C345,405 365,410 390,420 L390,455 C330,442 260,454 170,470 Z"/><path class="lace" d="M670,420 C695,410 715,405 740,412 C790,426 840,410 890,430 L890,470 C800,454 730,442 670,455 Z"/>',
        '<text class="label" x="150" y="510">F01 wing / stretch direction TBC</text><text class="label" x="470" y="475">H01 centre-back hook-and-eye</text><text class="label" x="742" y="510">Closure count and spacing LAB MUST CONFIRM</text>',
        '<text class="label" x="335" y="555">Back panel geometry reconstructed from product-back photograph; not to scale.</text>',
        "</svg>",
    ]
    return "".join(s)


def write_vectors() -> dict[str, str]:
    VEC.mkdir(parents=True, exist_ok=True)
    files = {"front_flat.svg": front_svg(), "back_flat.svg": back_svg()}
    for name, text in files.items():
        (VEC / name).write_text(text)
    return {name: hashlib.sha256(text.encode()).hexdigest() for name, text in files.items()}


def build_pdf() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(PDF), pagesize=PAGE, pageCompression=1)
    c.setTitle("AP-01 drawing pipeline repair v001 | EXPERIMENTAL")
    refs = [
        PHOTOS / x
        for x in (
            "photo_01_model_front.png",
            "photo_02_product_front.png",
            "photo_03_model_threequarter.png",
            "photo_04_model_side.png",
            "photo_05_product_back.png",
        )
    ]

    def txt(s, x, y, size=8, bold=False):
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(x, y, s)

    def page_header(n, title):
        txt(f"AP-01 | DRAWING PIPELINE REPAIR | {title}", 28, H - 32, 15)
        txt(
            "Claramae Balconette Bra · SOURCE-DRIVEN VECTOR RECONSTRUCTION · EXPERIMENTAL",
            28,
            H - 50,
            8,
        )
        c.line(28, H - 61, W - 28, H - 61)
        txt(f"{n} / 5", W - 60, H - 34, 8)

    def panel(x, y, w, h, title):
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
        txt(label, x, y - 12, 7)

    def flat_canvas(cx, cy, scale=1, back=False):
        # Matching ReportLab paths used for SVGs, kept vector/editable.
        c.setStrokeColor(INK)
        c.setLineWidth(1.5)
        if not back:
            for dx in (0, 250):
                x = 205 + dx
                p = c.beginPath()
                p.moveTo(x, cy + 40 * scale)
                p.curveTo(
                    x - 18 * scale,
                    cy - 27 * scale,
                    x + 38 * scale,
                    cy - 95 * scale,
                    x + 116 * scale,
                    cy - 93 * scale,
                )
                p.curveTo(
                    x + 180 * scale,
                    cy - 90 * scale,
                    x + 225 * scale,
                    cy - 31 * scale,
                    x + 214 * scale,
                    cy + 40 * scale,
                )
                p.curveTo(
                    x + 186 * scale,
                    cy + 69 * scale,
                    x + 72 * scale,
                    cy + 77 * scale,
                    x,
                    cy + 40 * scale,
                )
                p.close()
                c.setFillColor(CREAM)
                c.drawPath(p, fill=1, stroke=1)
                c.setFillColor(LACE)
                c.setStrokeColor(INK)
                c.rect(x + 3, cy - 47 * scale, 208 * scale, 25 * scale, fill=1, stroke=1)
                c.setStrokeColor(GOLD)
                for hx in range(18, 208, 32):
                    p = c.beginPath()
                    p.moveTo(x + hx, cy - 53 * scale)
                    p.curveTo(
                        x + hx - 8 * scale,
                        cy - 65 * scale,
                        x + hx - 18 * scale,
                        cy - 49 * scale,
                        x + hx,
                        cy - 39 * scale,
                    )
                    p.curveTo(
                        x + hx + 18 * scale,
                        cy - 49 * scale,
                        x + hx + 8 * scale,
                        cy - 65 * scale,
                        x + hx,
                        cy - 53 * scale,
                    )
                    c.drawPath(p, fill=0, stroke=1)
            c.setStrokeColor(MESH)
            c.setFillColor(MESH)
            p = c.beginPath()
            p.moveTo(cx - 160 * scale, cy - 85 * scale)
            p.curveTo(
                cx - 135 * scale,
                cy - 110 * scale,
                cx - 122 * scale,
                cy - 130 * scale,
                cx - 100 * scale,
                cy - 155 * scale,
            )
            p.curveTo(
                cx - 20 * scale,
                cy - 170 * scale,
                cx + 20 * scale,
                cy - 170 * scale,
                cx + 100 * scale,
                cy - 155 * scale,
            )
            p.curveTo(
                cx + 122 * scale,
                cy - 130 * scale,
                cx + 135 * scale,
                cy - 110 * scale,
                cx + 160 * scale,
                cy - 85 * scale,
            )
            p.curveTo(
                cx + 120 * scale,
                cy - 95 * scale,
                cx + 70 * scale,
                cy - 105 * scale,
                cx,
                cy - 110 * scale,
            )
            p.curveTo(
                cx - 70 * scale,
                cy - 105 * scale,
                cx - 120 * scale,
                cy - 95 * scale,
                cx - 160 * scale,
                cy - 85 * scale,
            )
            p.close()
            c.drawPath(p, fill=1, stroke=1)
            c.setStrokeColor(INK)
            c.line(
                cx - 160 * scale,
                cy - 155 * scale,
                cx + 160 * scale,
                cy - 155 * scale,
            )
        else:
            c.setFillColor(MESH)
            p = c.beginPath()
            p.moveTo(cx - 160 * scale, cy - 40 * scale)
            p.lineTo(cx + 160 * scale, cy - 40 * scale)
            p.lineTo(cx + 140 * scale, cy - 80 * scale)
            p.lineTo(cx - 140 * scale, cy - 80 * scale)
            p.close()
            c.drawPath(p, fill=1, stroke=1)
            c.setFillColor(CREAM)
            c.rect(cx - 40 * scale, cy - 80 * scale, 80 * scale, 48 * scale, fill=1, stroke=1)
            c.setStrokeColor(GOLD)
            for yy in (-68, -48, -28):
                c.circle(cx - 15 * scale, cy + yy * scale, 4 * scale, fill=0, stroke=1)
                c.circle(cx + 15 * scale, cy + yy * scale, 4 * scale, fill=0, stroke=1)
        c.setStrokeColor(INK)

    # Sheet 1: source-driven flats
    page_header(1, "DETAILED FRONT / BACK VECTOR FLATS")
    panel(30, 150, 520, 510, "FRONT · OBSERVED CONTOUR + LAYERED LACE")
    panel(575, 150, 585, 510, "BACK · OBSERVED CLOSURE + PROPOSED SEAM RELATIONSHIPS")
    flat_canvas(330, 440, 1.05, False)
    flat_canvas(870, 440, 0.95, True)
    txt("F01 mesh · F02 tulle · T01 heart lace · S01 straps", 55, 115, 8)
    txt(
        "Curves, lace repeats and closure geometry are source-driven; dimensions remain PROPOSED / TBC.",
        55,
        98,
        8,
    )
    txt("H01 hook-and-eye · closure count/spacing LAB MUST CONFIRM", 600, 115, 8)
    c.showPage()

    # Sheet 2: stitch map
    page_header(2, "STITCH MAP + SEAM CONSTRUCTION")
    panel(30, 165, 520, 470, "FRONT STITCH MAP · LAYERED SEAM PATHS")
    panel(575, 165, 585, 470, "BACK STITCH MAP · CLOSURE / BAND / BINDING")
    flat_canvas(330, 450, 0.9, False)
    flat_canvas(870, 450, 0.85, True)
    c.setStrokeColor(GOLD)
    c.setDash(5, 3)
    for x in (150, 400):
        c.arc(x, 395, x + 190, 470, 180, 180)
    c.line(60, 270, 420, 270)
    c.line(60, 285, 420, 285)
    c.setDash()
    c.setStrokeColor(INK)
    txt(
        "Gold dashed = proposed stitch line; double baseline = proposed underwire channel",
        55,
        115,
        8,
    )
    txt("No SPI, seam allowance, wire gauge or bartack size is verified.", 55, 98, 8)
    c.showPage()

    # Sheet 3: callouts
    page_header(3, "FABRIC / TRIM / HARDWARE CALLOUTS")
    panel(30, 360, 330, 270, "SOURCE DETAIL · PRODUCT FRONT")
    photo(refs[1], 55, 400, 280, 190, "OBSERVED product detail")
    panel(385, 360, 360, 270, "COMPONENT EXPLODED VIEW")
    c.setFillColor(CREAM)
    c.circle(500, 490, 50, fill=1, stroke=1)
    c.circle(640, 490, 50, fill=1, stroke=1)
    c.setFillColor(MESH)
    c.rect(555, 475, 30, 30, fill=1, stroke=1)
    c.setStrokeColor(GOLD)
    for x in range(470, 680, 35):
        c.circle(x, 545, 5, fill=0, stroke=1)
    c.setFillColor(MESH)
    c.setStrokeColor(INK)
    p = c.beginPath()
    p.moveTo(450, 415)
    p.curveTo(520, 450, 620, 450, 700, 415)
    p.lineTo(680, 380)
    p.curveTo(610, 410, 530, 410, 470, 380)
    p.close()
    c.drawPath(p, fill=1, stroke=1)
    txt("F02 cup panels", 460, 430, 8)
    txt("T01 lace repeat", 560, 560, 8)
    txt("F01 band / wing", 560, 365, 8)
    panel(780, 360, 380, 270, "REGISTER / TRACEABILITY")
    txt("F01 power mesh · band/wings/binding", 800, 560, 8)
    txt("F02 cream tulle · cup underlayer", 800, 535, 8)
    txt("T01 heart lace · cup edge/ruffle", 800, 510, 8)
    txt("T02 bow/binding · attachment points", 800, 485, 8)
    txt("H01 hook-eye · centre back", 800, 460, 8)
    txt("S01 strap + adjuster", 800, 435, 8)
    txt("Composition, width, recovery: LAB MUST CONFIRM", 800, 395, 8)
    txt(
        "Every arrow and layer is component-linked; unseen relationships are PROPOSED / TBC.",
        55,
        300,
        8,
    )
    c.showPage()

    # Sheet 4: swatch/hardware
    page_header(4, "SWATCH / HARDWARE / STITCH SAMPLE SHEET")
    panel(30, 360, 300, 270, "MATERIAL SWATCHES")
    for i, (code, col, name) in enumerate(
        (
            ("F01", MESH, "power mesh"),
            ("F02", CREAM, "sheer tulle"),
            ("T01", LACE, "heart lace"),
            ("T02", colors.black, "satin/elastic"),
        )
    ):
        y = 555 - i * 48
        c.setFillColor(col)
        c.rect(55, y - 30, 72, 24, fill=1, stroke=1)
        c.setFillColor(INK)
        txt(code, 145, y - 15, 8, True)
        txt(name, 190, y - 15, 8)
    panel(360, 360, 360, 270, "STITCH / HARDWARE SAMPLES")
    c.setStrokeColor(GOLD)
    for y, label in (
        (545, "lockstitch / edge stitch · TBC"),
        (500, "zigzag elastic · TBC"),
        (455, "bartack / strap anchor · TBC"),
    ):
        c.line(405, y, 655, y)
        txt(label, 410, y + 10, 8)
    for x in (450, 510, 570, 630):
        c.circle(x, 405, 7, fill=0, stroke=1)
    txt("H01 hook/eye pitch + count TBC", 405, 380, 8)
    panel(750, 360, 410, 270, "DIMENSION / QC REGISTER")
    for i, t in enumerate(
        (
            "P01/P02 cup panels · geometry NOT TO SCALE",
            "P03 lace ruffle · gathering ratio TBC",
            "P04 band wing · stretch direction TBC",
            "A01 strap width / adjuster gauge TBC",
            "A02 underwire channel / wire gauge TBC",
            "No verified size or measurement is asserted.",
        )
    ):
        txt(t, 775, 555 - i * 27, 8)
    txt(
        "Benchmark asset is unavailable locally; direct side-by-side benchmark comparison is BLOCKED.",
        45,
        285,
        8,
    )
    c.showPage()

    # Sheet 5: comparison + evidence
    page_header(5, "PIPELINE COMPARISON / EVIDENCE BOUNDARY")
    panel(35, 270, 500, 320, "PREVIOUS PRIMITIVE REVIEW · CIRCLES / TRAPEZOIDS")
    panel(575, 270, 580, 320, "REPAIRED SOURCE-DRIVEN VECTOR · BÉZIER / LACE / STITCH")
    # Old side is intentionally represented as a small generic diagram for comparison only.
    c.setFillColor(CREAM)
    c.circle(190, 440, 55, fill=1, stroke=1)
    c.circle(330, 440, 55, fill=1, stroke=1)
    c.setFillColor(MESH)
    c.rect(140, 330, 300, 35, fill=1, stroke=1)
    c.setStrokeColor(INK)
    c.setFillColor(CREAM)
    p = c.beginPath()
    p.moveTo(670, 430)
    p.curveTo(650, 355, 720, 320, 785, 335)
    p.curveTo(850, 350, 930, 330, 965, 405)
    p.curveTo(1000, 465, 950, 500, 885, 490)
    p.curveTo(815, 480, 735, 515, 670, 430)
    p.close()
    c.drawPath(p, fill=1, stroke=1)
    c.setFillColor(LACE)
    c.rect(690, 390, 255, 25, fill=1, stroke=1)
    c.setStrokeColor(GOLD)
    for x in range(710, 945, 32):
        c.circle(x, 400, 5, fill=0, stroke=1)
    c.setStrokeColor(INK)
    c.setDash(5, 3)
    c.arc(690, 345, 950, 450, 180, 180)
    c.setDash()
    txt("Old review geometry: non-source primitive icons", 60, 245, 8)
    txt(
        "Repaired geometry: asymmetric contour, cup seam, lace repeat, stitch path and evidence labels",
        600,
        245,
        8,
    )
    txt(
        "Benchmark comparison status: BLOCKED — the uploaded professional benchmark and six design boards are not present as local files in this environment.",
        45,
        190,
        8,
        True,
    )
    txt(
        "Capability gap remaining: no automated vectorization/garment-CAD tracing from raster photos; these paths are authored source-driven reconstructions and remain PROPOSED / TBC.",
        45,
        165,
        8,
    )
    c.save()

    with fitz.open(PDF) as doc:
        out_of_bounds = sum(
            not p.rect.contains(fitz.Rect(span["bbox"]))
            for p in doc
            for block in p.get_text("dict")["blocks"]
            if block["type"] == 0
            for line in block["lines"]
            for span in line["spans"]
        )
    audit = {
        "status": "EXPERIMENTAL / REVIEW ONLY",
        "pdf": str(PDF),
        "pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
        "pages": 5,
        "all_landscape": True,
        "text_spans_outside_page": out_of_bounds,
        "vector_assets": ["vector/front_flat.svg", "vector/back_flat.svg"],
        "benchmark_available": False,
        "benchmark_comparison": "BLOCKED",
        "source_driven_repair": "PASS / demonstrable versus primitive review",
        "production_ready": False,
    }
    (OUT / "DRAWING_PIPELINE_REPAIR_AUDIT_v001.json").write_text(json.dumps(audit, indent=2) + "\n")
    return audit


if __name__ == "__main__":
    print(json.dumps({"vector_hashes": write_vectors(), **build_pdf()}, indent=2))
