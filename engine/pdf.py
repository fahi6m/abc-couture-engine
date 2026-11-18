"""Small, deterministic PDF dossier builder using ReportLab."""

from pathlib import Path

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from .models import VIEW_SLOTS, Project
from .plates import (
    render_construction,
    render_four_view,
    render_material_register,
    render_technical,
)


def build_dossier(
    project: Project, output: str | Path, original_image: str | Path | None = None
) -> Path:
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(destination), pagesize=landscape(A4))
    width, height = landscape(A4)
    canvas.setTitle(f"ABC Couture Dossier — {project.name}")
    canvas.setFont("Helvetica-Bold", 20)
    canvas.drawString(54, height - 72, project.name)
    canvas.setFont("Helvetica", 10)
    canvas.drawString(54, height - 92, "Phase 1 scaffold — protocol-dependent content blocked")
    if original_image:
        canvas.drawImage(
            ImageReader(str(original_image)),
            54,
            90,
            width=width - 108,
            height=height - 210,
            preserveAspectRatio=True,
            anchor="c",
            anchorAtXY=False,
            showBoundary=True,
        )
        canvas.setFont("Helvetica-Oblique", 8)
        canvas.drawString(
            54, 72, "REFERENCE IMAGE — SYNTHETIC ENGINEERING FIXTURE; NOT A GARMENT SOURCE"
        )
    canvas.showPage()
    canvas.setFont("Helvetica-Bold", 16)
    canvas.drawString(54, height - 72, "Contents")
    canvas.setFont("Helvetica", 10)
    for index, title in enumerate(("Cover", "Contents", "Evidence and assets", "View slots"), 1):
        canvas.drawString(70, height - 100 - index * 18, f"{index}. {title}")
    canvas.showPage()
    canvas.setFont("Helvetica-Bold", 16)
    canvas.drawString(54, height - 72, "View slots")
    canvas.setFont("Helvetica", 10)
    for index, slot in enumerate(VIEW_SLOTS):
        canvas.drawString(70, height - 100 - index * 18, f"{slot}: UNSEEN / TBC")
    canvas.save()
    return destination


def build_protocol_demo(project: Project, output: str | Path, original_image: str | Path) -> Path:
    """Build the protocol minimum: cover plus four mandatory plates per look."""
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(destination), pagesize=landscape(A4))
    width, height = landscape(A4)
    canvas.setTitle(f"ABC Protocol Demonstration — {project.name}")
    canvas.setFont("Helvetica-Bold", 20)
    canvas.drawString(36, height - 48, project.name)
    canvas.drawString(36, height - 76, "ABC PROTOCOL DEMONSTRATION — SYNTHETIC ASSET ONLY")
    canvas.drawImage(
        ImageReader(str(original_image)),
        36,
        100,
        width=width - 72,
        height=height - 210,
        preserveAspectRatio=True,
        anchor="c",
        showBoundary=True,
    )
    canvas.setFont("Helvetica", 8)
    canvas.drawString(
        36, 72, "COVER REFERENCE: SYNTHETIC ENGINEERING FIXTURE — NOT AN ORIGINAL GARMENT REFERENCE"
    )
    canvas.showPage()
    for renderer in (
        render_four_view,
        render_technical,
        render_construction,
        render_material_register,
    ):
        renderer(canvas)
        canvas.showPage()
    canvas.save()
    return destination
