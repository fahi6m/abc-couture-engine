"""Five-page real-reference pilot dossier renderer."""

from pathlib import Path

from PIL import Image
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from engine.artwork_lock import verify_locked_artwork

PAGE = landscape(A4)


def _header(canvas: Canvas, title: str, page: int) -> None:
    width, height = PAGE
    canvas.setFont("Helvetica-Bold", 14)
    canvas.drawString(28, height - 30, title)
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(width - 28, height - 28, f"ABC F623MTILME4N0000 · {page} / 5")
    canvas.line(28, height - 38, width - 28, height - 38)


def _image_fit(canvas: Canvas, path: Path, x: float, y: float, w: float, h: float) -> None:
    with Image.open(path) as image:
        iw, ih = image.size
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    canvas.drawImage(
        ImageReader(str(path)),
        x + (w - dw) / 2,
        y + (h - dh) / 2,
        width=dw,
        height=dh,
        preserveAspectRatio=True,
    )


def _lines(canvas: Canvas, items: list[str], x: float, y: float, leading: float = 13) -> None:
    canvas.setFont("Helvetica", 8)
    for index, item in enumerate(items):
        canvas.drawString(x, y - index * leading, item)


def _flat(canvas: Canvas, x: float, y: float, back: bool = False) -> None:
    """Observed silhouette diagram; deliberately not a production pattern."""
    path = canvas.beginPath()
    path.moveTo(x + 30, y + 240)
    path.lineTo(x + 85, y + (205 if back else 225))
    path.lineTo(x + 115, y + 185)
    path.lineTo(x + 105, y + 20)
    path.lineTo(x + 10, y + 20)
    path.lineTo(x, y + 185)
    path.lineTo(x + 30, y + 240)
    canvas.drawPath(path)
    for offset in (80, 120, 155):
        canvas.line(x + 8, y + offset, x + 108, y + offset - 18)
    canvas.setFont("Helvetica", 7)
    canvas.drawCentredString(x + 58, y, "BACK — OBSERVED" if back else "FRONT — OBSERVED")


def build_pilot_dossier(root: str | Path, output: str | Path) -> Path:
    root = Path(root)
    refs = root / "reference"
    generated = root / "generated" / "four_view_couture.png"
    verify_locked_artwork("abc_style_anchor", generated)
    product_front = refs / "product_front.jpeg"
    product_back = refs / "product_back.jpeg"
    model_front = refs / "model_front.jpeg"
    model_back = refs / "model_back.jpeg"
    detail_front = refs / "detail_front.jpeg"
    closeup = refs / "sequin_closeup.jpeg"
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(destination), pagesize=PAGE, pageCompression=1)
    width, height = PAGE

    _header(canvas, "ONE-SHOULDER SEQUIN DRESS · PILOT COVER", 1)
    _image_fit(canvas, product_front, 28, 55, width * 0.48, height - 110)
    canvas.setFont("Helvetica-Bold", 18)
    canvas.drawString(width * 0.54, height - 105, "ONE-SHOULDER SEQUIN DRESS")
    _lines(
        canvas,
        [
            "ABC code: F623MTILME4N0000",
            "Colour: Black · Made in Italy",
            "Source: supplied D&G Cocktail & Evening 2026 PDF, page 3",
            "Reference set: 6 original embedded photographs",
            "Dossier: 1 look · 5 pages",
            "Visual fidelity status: PARTIAL — generated side/back remain TBC",
        ],
        width * 0.54,
        height - 145,
        18,
    )
    canvas.showPage()

    _header(canvas, "PLATE 1 · FOUR-VIEW COUTURE ILLUSTRATION", 2)
    _image_fit(canvas, generated, 28, 55, width - 56, height - 105)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(28, 42, "GENERATED FROM ORIGINAL REFERENCES · FRONT OBSERVED · SIDE/THREE-QUARTER/BACK PROPOSED / TBC")
    canvas.showPage()

    _header(canvas, "PLATE 2 · TECHNICAL FLATS, PATTERN STUDIES & MATERIALS", 3)
    _image_fit(canvas, product_front, 28, 80, 150, 390)
    _image_fit(canvas, product_back, 180, 80, 150, 390)
    _flat(canvas, 375, 180, False)
    _flat(canvas, 535, 180, True)
    _lines(
        canvas,
        [
            "OBSERVED: asymmetric one-shoulder neckline; fitted waist and mini skirt.",
            "OBSERVED: diagonal pleats/draping; sequin-covered outer surface.",
            "SOURCE TEXT: side zip; satin inner hem; waist-to-hem length 40 cm, IT 40.",
            "PATTERN SHAPES / SEAM ALLOWANCES / LINING / INTERNAL SUPPORT: UNSEEN / TBC.",
            "NOT TO SCALE — LAB / ATELIER MUST CONFIRM BEFORE CUTTING.",
        ],
        355,
        145,
        14,
    )
    canvas.showPage()

    _header(canvas, "PLATE 3 · CONSTRUCTION, WORKMANSHIP & ACCESSORIES", 4)
    _image_fit(canvas, detail_front, 28, 210, 250, 280)
    _image_fit(canvas, model_back, 295, 210, 250, 280)
    _image_fit(canvas, closeup, 565, 210, 245, 280)
    _lines(
        canvas,
        [
            "OBSERVED: dense black sequin surface; diagonal drape/pleat lines across bodice and skirt.",
            "OBSERVED: asymmetric shoulder coverage and close fitted silhouette.",
            "SOURCE TEXT: side zip closure and satin inner hem.",
            "ZIP TYPE, LENGTH, TAPE, TEETH, SLIDER, STOPS AND INTERNAL FINISH: UNSEEN / TBC.",
            "SEQUIN ATTACHMENT, BASE FABRIC, LINING, SUPPORT, SEAMS AND ASSEMBLY: UNSEEN / TBC.",
            "PROPOSED SEQUENCE / TBC: verify pattern → test drape → apply surface → fit → close → finish hem.",
            "ACCESSORIES SHOWN ON MODEL ARE STYLING REFERENCES; NOT ORIGINAL DRESS COMPONENTS.",
        ],
        28,
        175,
        15,
    )
    canvas.showPage()

    _header(canvas, "PLATE 4 · ORIGINAL REFERENCES & FABRIC, TRIM & COLOUR REGISTER", 5)
    images = [product_front, model_front, detail_front, model_back, product_back, closeup]
    for index, image in enumerate(images):
        col, row = index % 6, index // 6
        _image_fit(canvas, image, 28 + col * 130, 290 - row * 180, 118, 190)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(28, 270, "ALL SIX IMAGES ABOVE ARE ORIGINAL PDF-EMBEDDED REFERENCES; NO RETOUCHING OR RECOLOURING")
    _lines(
        canvas,
        [
            "F01 · Black sequin-covered outer surface · dress body · OBSERVED · fibre composition TBC",
            "T01 · Satin inner hem · hem interior · SOURCE TEXT / UNSEEN · composition and colour TBC",
            "C01 · Side zip closure · side seam location · SOURCE TEXT / UNSEEN · specification TBC",
            "COLOUR · Black · OBSERVED / source text · physical swatch and Pantone TBC",
            "LAB MUST CONFIRM: base textile, lining, sequin material/attachment, stretch, weight and recovery.",
        ],
        28,
        235,
        17,
    )
    canvas.save()
    return destination
