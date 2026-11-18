"""Protocol plate renderers.

These renderers deliberately produce labelled engineering plates. They do not
invent garment measurements, hidden construction, or visual fidelity.
"""

from pathlib import Path

from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas


def _header(canvas: Canvas, title: str, subtitle: str) -> None:
    width, height = canvas._pagesize
    canvas.setFont("Helvetica-Bold", 16)
    canvas.drawString(36, height - 42, title)
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(width - 36, height - 40, subtitle)


def _box(canvas: Canvas, x: float, y: float, w: float, h: float, label: str) -> None:
    canvas.rect(x, y, w, h)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawCentredString(x + w / 2, y + h / 2, label)


def render_four_view(canvas: Canvas, look_name: str = "SYNTHETIC LOOK") -> None:
    _header(canvas, "PLATE 1 — COMPLETE COUTURE ILLUSTRATION", "ABC / SYNTHETIC DEMO")
    width, _ = canvas._pagesize
    for i, view in enumerate(("FRONT", "TRUE SIDE / PROFILE", "THREE-QUARTER", "BACK")):
        _box(canvas, 30 + i * (width - 60) / 4, 100, (width - 72) / 4, 350, view)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(
        36,
        72,
        f"{look_name} — all views: UNSEEN / TBC; visual fidelity requires real reference comparison",
    )


def render_technical(canvas: Canvas) -> None:
    _header(canvas, "PLATE 2 — TECHNICAL FLATS, PATTERN & MATERIALS", "NOT TO SCALE")
    width, _ = canvas._pagesize
    _box(canvas, 36, 250, width / 3 - 48, 190, "FRONT FLAT\nOBSERVED / TBC")
    _box(canvas, width / 3 + 12, 250, width / 3 - 48, 190, "BACK FLAT\nOBSERVED / TBC")
    _box(canvas, 2 * width / 3 - 12, 250, width / 3 - 48, 190, "PATTERN PIECES\nLAB MUST CONFIRM")
    _box(canvas, 36, 80, width - 72, 120, "FABRIC / LACE / MATERIAL SWATCH STUDIES — TBC")


def render_construction(canvas: Canvas) -> None:
    _header(canvas, "PLATE 3 — CONSTRUCTION, WORKMANSHIP & ACCESSORIES", "PROPOSED / TBC")
    width, _ = canvas._pagesize
    for i, label in enumerate(("SEAM / EDGE", "CLOSURE", "LAYER SECTION", "ACCESSORIES")):
        _box(canvas, 36 + i * (width - 72) / 4, 160, (width - 90) / 4, 260, label)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(
        36,
        100,
        "Numbered assembly sequence and sample controls require garment evidence; no hidden construction inferred.",
    )


def render_material_register(canvas: Canvas) -> None:
    _header(canvas, "PLATE 4 — ORIGINAL REFERENCES & MATERIAL REGISTER", "SOURCE PRESERVED")
    width, height = canvas._pagesize
    _box(canvas, 36, 120, width * 0.36, height - 210, "ORIGINAL REFERENCE IMAGE SLOT")
    x, y = width * 0.44, height - 110
    canvas.setFont("Helvetica-Bold", 8)
    headings = ("CODE", "TYPE / POSITION", "COLOUR", "COMPOSITION", "STATUS")
    for i, heading in enumerate(headings):
        canvas.drawString(x, y - i * 52, heading)
        canvas.line(x, y - 8 - i * 52, width - 36, y - 8 - i * 52)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(x, 100, "All unverified values: LAB MUST CONFIRM / TBC")


def render_original_reference(canvas: Canvas, image: str | Path | None) -> None:
    if image:
        width, height = canvas._pagesize
        canvas.drawImage(
            ImageReader(str(image)),
            36,
            100,
            width=width - 72,
            height=height - 190,
            preserveAspectRatio=True,
            anchor="c",
            showBoundary=True,
        )
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(
        36, 72, "ORIGINAL REFERENCE — SYNTHETIC ENGINEERING FIXTURE; NOT A GARMENT SOURCE"
    )
