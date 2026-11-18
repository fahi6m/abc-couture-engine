"""Source constrained revised ABC pilot; vector studies are schematic and TBC."""

from pathlib import Path

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from engine.artwork_lock import verify_locked_artwork

PAGE = landscape(A4)
NAMES = (
    "Visual cover", "Four-view illustration", "Technical flats",
    "Construction studies", "Original references I", "Pattern study / TBC",
    "Fabric, trim & colour register", "Original references II",
)


def build_revised(root: Path, output: Path) -> list[dict]:
    """Return raster placement metadata for an independent effective-PPI audit."""
    refs = root / "reference"
    paths = {
        "front": refs / "product_front.jpeg",
        "model": refs / "model_front.jpeg",
        "detail": refs / "detail_front.jpeg",
        "back_model": refs / "model_back.jpeg",
        "back": refs / "product_back.jpeg",
        "sequins": refs / "sequin_closeup.jpeg",
        "views": root / "generated/four_view_couture_revised.png",
    }
    verify_locked_artwork("black_dress_revised", paths["views"])
    for path in paths.values():
        if not path.is_file():
            raise FileNotFoundError(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(output), pagesize=PAGE, pageCompression=1)
    c.setTitle("ABC Couture — F623MTILME4N0000 — Revised pilot / TBC")
    placements = []
    width, height = PAGE

    def label(text, x, y, size=8, bold=False):
        c.setFillColor(colors.black)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(x, y, text)

    def lines(items, x, y, lead=13, size=8):
        for item in items:
            label(item, x, y, size)
            y -= lead

    def photo(key, x, y, w, h, page, caption=None):
        path = paths[key]
        with Image.open(path) as im:
            iw, ih = im.size
        scale = min(w / iw, h / ih)
        pw, ph = iw * scale, ih * scale
        px, py = x + (w - pw) / 2, y + (h - ph) / 2
        c.drawImage(ImageReader(str(path)), px, py, width=pw, height=ph)
        placements.append({
            "page": page, "asset": str(path), "native_px": [iw, ih],
            "placement_pt": [round(pw, 2), round(ph, 2)],
            "effective_ppi": [round(iw * 72 / pw, 1), round(ih * 72 / ph, 1)],
        })
        if caption:
            label(caption, x, y - 11, 7)

    def header(num, name, technical=False):
        c.bookmarkPage(f"p{num}")
        label(f"ABC · F623MTILME4N0000 · {name}", 30, height - 32, 12, True)
        c.line(30, height - 40, width - 30, height - 40)
        label(f"LOOK 1/1   ·   PDF PAGE {num}/{len(NAMES)}", width - 200, 20, 7)
        if technical:
            photo("front", width - 112, height - 115, 75, 68, num, "ORIGINAL FRONT")

    def box(x, y, w, h, title, status=""):
        c.rect(x, y, w, h)
        label(title, x + 8, y + h - 16, 9, True)
        if status:
            label(status, x + 8, y + 8, 7)

    # Cover with a clickable index.
    header(1, NAMES[0])
    photo("front", 35, 78, 310, height - 140, 1, "ORIGINAL PRODUCT FRONT · SOURCE PDF PAGE 3")
    label("ONE-SHOULDER SEQUIN DRESS", 365, height - 95, 18, True)
    lines([
        "Dolce & Gabbana · black · source item F623MTILME4N0000",
        "1 look · 8 landscape pages · original Italian ABC protocol",
        "REVISED PILOT · TECHNICAL AND FIDELITY GATES OPEN",
        "Click a section below:",
    ], 365, height - 125, 22)
    for i, name in enumerate(NAMES[1:], 2):
        y = height - 240 - (i - 2) * 25
        label(f"{i}. {name}", 385, y, 9)
        c.linkRect("", f"p{i}", (380, y - 3, width - 30, y + 12), relative=0)
    c.showPage()

    # Plate 1 is illustration only.
    header(2, NAMES[1])
    photo("views", 28, 62, width - 56, height - 112, 2)
    label("Side/three-quarter: PROPOSED / TBC · footwear: ADDED STYLING / PROPOSED", 30, 50, 7)
    c.showPage()

    # Plate 2. Vector contour and observed drape indications.
    header(3, NAMES[2], True)
    photo("front", 34, 175, 170, 285, 3, "PRODUCT FRONT · OBSERVED")
    photo("back", 218, 175, 170, 285, 3, "PRODUCT BACK · OBSERVED")
    for x, side in ((430, "FRONT"), (605, "BACK")):
        box(x, 215, 145, 250, f"{side} FLAT", "VECTOR · NOT TO SCALE")
        p = c.beginPath()
        p.moveTo(x + 27, 405)
        p.lineTo(x + 80, 442 if side == "FRONT" else 420)
        p.lineTo(x + 115, 402)
        p.lineTo(x + 103, 247)
        p.lineTo(x + 38, 247)
        p.close()
        c.drawPath(p)
        for dy in (0, 35, 70):
            c.line(x + 40, 292 + dy, x + 104, 280 + dy)
    lines([
        "OBSERVED: single asymmetric shoulder, fitted short skirt, diagonal drape, sequin surface.",
        "SOURCE TEXT: side zip and satin inner hem; exact placement and interior are UNSEEN / TBC.",
        "Drape lines indicate visible direction only; seam paths and garment piece count are TBC.",
    ], 32, 139, 18)
    c.showPage()

    # Plate 3: actual vector callout studies, no claimed hidden structure.
    header(4, NAMES[3], True)
    box(35, 255, 240, 210, "A · VISIBLE DIAGONAL DRAPE", "OBSERVED surface direction; inner fold TBC")
    for i in range(3):
        c.bezier(60, 390 - 30*i, 125, 410 - 30*i, 178, 328 - 30*i, 245, 340 - 30*i)
    box(290, 255, 240, 210, "B · SEQUIN SURFACE", "OBSERVED sparkle; attachment UNSEEN / TBC")
    for row in range(5):
        for col in range(9):
            c.circle(315 + col * 22, 285 + row * 25, 2.5, stroke=1, fill=0)
    box(545, 255, 265, 210, "C · SIDE ZIP / HEM", "SOURCE TEXT; geometry PROPOSED / TBC")
    c.setDash(4, 3)
    c.line(582, 300, 582, 405)
    c.setDash()
    c.line(575, 300, 592, 300)
    c.line(575, 405, 592, 405)
    c.rect(690, 290, 80, 65)
    c.line(690, 315, 770, 315)
    lines([
        "PROPOSED / TBC ASSEMBLY: 1 verify pattern and base textile; 2 test drape; 3 confirm",
        "sequin application; 4 fit sample; 5 verify side zip; 6 confirm and finish satin inner hem.",
        "LAB MUST CONFIRM: shoulder balance, waist fit, drape symmetry, sequin retention, zip",
        "operation, hem finish. No interior layer or stitch specification is verified.",
    ], 35, 225, 17)
    c.showPage()

    # Plate 4 reference images, native JPEG bytes embedded via ImageReader.
    header(5, NAMES[4])
    for key, x, caption in (
        ("front", 35, "01 PRODUCT FRONT"), ("model", 235, "02 WORN FRONT"),
        ("detail", 435, "03 NECKLINE DETAIL"), ("back_model", 635, "04 WORN BACK")
    ):
        photo(key, x, 110, 170, 345, 5, caption)
    label("All four images are original PDF embeds · native 588 × 750 px · source page 3", 35, 72, 8)
    c.showPage()

    # Supplementary pattern feasibility sheet. All panel boundaries are unknown.
    header(6, NAMES[5], True)
    box(35, 205, 245, 240, "P01 · FRONT STUDY / TBC", "Shape inferred from silhouette; not a cut pattern")
    box(295, 205, 245, 240, "P02 · BACK STUDY / TBC", "Panel count, joins and shape LAB MUST CONFIRM")
    box(555, 205, 255, 240, "P03 · DRAPE STUDY / TBC", "Separate piece status UNSEEN / TBC")
    for x in (95, 355, 615):
        c.setDash(3, 3)
        c.rect(x, 255, 110, 120)
        c.setDash()
        c.rect(x + 8, 263, 94, 104)
        c.line(x + 55, 275, x + 55, 345)
        label("GRAIN TBC", x + 28, 380, 7)
        label("CUT / SEW TBC", x + 20, 245, 7)
    lines([
        "Separate study cells do not establish three actual garment pieces. Cutting line (dashed),",
        "stitch line (solid), notches, grain, seam allowance and matching edges: all TBC.",
        "NOT TO SCALE — NON IN SCALA. No industrial pattern may be cut from this page.",
        "Measure wearer and sample; confirm neckline, bust support, waist, hip, hem and closure.",
    ], 35, 178, 19)
    c.showPage()

    # Full register on its own page.
    header(7, "FABRIC, TRIM & COLOUR REGISTER", True)
    rows = [
        ("F01", "Sequin surface · entire dress", "Black / visually matched", "Fibre %, base, attachment: LAB TBC"),
        ("F02", "Base textile · under sequins", "Colour UNSEEN / TBC", "Type, structure, fibre %, weight: LAB TBC"),
        ("T01", "Satin inner hem · source text", "Colour UNSEEN / TBC", "Fibre %, width, finish: LAB TBC"),
        ("T02", "Side zip · source text", "Colour UNSEEN / TBC", "Length, tape, teeth, slider, stops: LAB TBC"),
    ]
    y = 438
    for code, where, colour, composition in rows:
        c.rect(35, y - 58, width - 70, 62)
        label(code, 44, y - 13, 9, True)
        label(where, 90, y - 13, 8)
        label(colour, 90, y - 29, 8)
        label(composition, 90, y - 45, 8)
        y -= 69
    lines([
        "F01: visible black sequins; sheen and dense coverage OBSERVED. Fibre and transparency TBC.",
        "PANTONE TBC. APPROXIMATE VISUAL MATCH — TO BE CONFIRMED WITH PHYSICAL SWATCH.",
        "COMPOSITION TBC — LAB / SUPPLIER TO CONFIRM.",
        "Stretch, recovery, thickness, useful width and motif repeat: LAB MUST CONFIRM.",
    ], 35, 126, 17)
    c.showPage()

    header(8, NAMES[7])
    photo("back", 120, 160, 235, 310, 8, "05 PRODUCT BACK · ORIGINAL")
    photo("sequins", 455, 160, 235, 310, 8, "06 SEQUIN CLOSE-UP · ORIGINAL")
    lines([
        "Original PDF page 3 · extracted images preserved without retouching or recolouring.",
        "Close-up shows surface sparkle; individual attachment, backing and fibre are not resolved.",
    ], 35, 100, 18)
    c.save()
    return placements
