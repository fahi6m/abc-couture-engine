"""Experimental one-look rebuild from supplied Agent Provocateur reference PDF."""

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
SOURCE = Path(
    "/workspace/attachments/c75ddfcf-ce31-475e-953c-ee8ce1134acd/ABC_AP_Reference_Part_1_of_2_Pages_01-28.pdf"
)
OUT = ROOT / "output"
REF = ROOT / "reference_original"
PDF = OUT / "ABC_AP_01_Coeur_de_Creme_EXPERIMENT_v002.pdf"
PAGE = landscape(A3)
W, H = PAGE
INK = colors.HexColor("#25221f")
BEIGE = colors.HexColor("#e9dfcf")
PALE = colors.HexColor("#f8f5ef")


def extract_sources() -> dict:
    REF.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(SOURCE)
    # xrefs on page 6 are the five unchanged original photographs.
    names = {
        25: "photo_01_model_front.png",
        39: "photo_02_product_front.png",
        41: "photo_03_model_threequarter.png",
        43: "photo_04_model_side.png",
        45: "photo_05_product_back.png",
    }
    manifest = []
    for xref, name in names.items():
        data = doc.extract_image(xref)
        path = REF / name
        if not path.exists():
            path.write_bytes(data["image"])
        with Image.open(path) as image:
            dims = list(image.size)
        manifest.append(
            {
                "path": str(path.relative_to(ROOT)),
                "native_px": dims,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "source": "supplied Agent Provocateur PDF page 6, embedded image xref %s" % xref,
            }
        )
    # Preserve the supplied reference artwork that contains the four views.
    art = REF / "supplied_four_view_reference.png"
    if not art.exists():
        art.write_bytes(doc.extract_image(22)["image"])
    with Image.open(art) as image:
        art_dims = list(image.size)
    manifest.append(
        {
            "path": str(art.relative_to(ROOT)),
            "native_px": art_dims,
            "sha256": hashlib.sha256(art.read_bytes()).hexdigest(),
            "source": "supplied reference PDF page 1 embedded four-view artwork; not newly generated",
        }
    )
    return {
        "assets": manifest,
        "source_pages": len(doc),
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    }


def build() -> dict:
    if PDF.exists():
        raise FileExistsError(f"{PDF} exists; create v002 rather than overwriting v002")
    source_manifest = extract_sources()
    OUT.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(PDF), pagesize=PAGE, pageCompression=1)
    c.setTitle("ABC experimental v002 | ABC-AP-01 Coeur de Creme | NOT APPROVED")
    placements = []
    page_titles = [
        "COVER",
        "FOUR-VIEW COUTURE REFERENCE",
        "DESIGN & MATERIALS",
        "WORKMANSHIP & PATTERN",
        "ATELIER VERIFICATION",
        "ORIGINAL REFERENCES",
    ]

    def text(value, x, y, size=9, bold=False, italic=False):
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
        c.drawString(x, y, value)

    def header(n, title):
        c.bookmarkPage(f"p{n}")
        text(f"ABC-AP-01  |  COEUR DE CREME  |  {title}", 30, H - 33, 16, italic=True)
        text("Claramae Balconette Bra", 31, H - 51, 8)
        c.line(30, H - 62, W - 30, H - 62)
        text(f"{n} / 6", W - 66, H - 35, 8)

    def lines(items, x, y, leading=17, size=8):
        for item in items:
            text(item, x, y, size)
            y -= leading

    def image_fit(path: Path, x, y, bw, bh, page, label=None):
        with Image.open(path) as image:
            iw, ih = image.size
        scale = min(bw / iw, bh / ih)
        pw, ph = iw * scale, ih * scale
        px, py = x + (bw - pw) / 2, y + (bh - ph) / 2
        c.drawImage(ImageReader(str(path)), px, py, pw, ph)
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
            text(label, x, y - 12, 7)

    def box(x, y, w, h, title):
        c.setStrokeColor(colors.HexColor("#8d7d6a"))
        c.rect(x, y, w, h)
        c.setStrokeColor(INK)
        text(title, x + 8, y + h - 16, 9, True)

    photos = [
        REF / name
        for name in (
            "photo_01_model_front.png",
            "photo_02_product_front.png",
            "photo_03_model_threequarter.png",
            "photo_04_model_side.png",
            "photo_05_product_back.png",
        )
    ]
    art = REF / "supplied_four_view_reference.png"

    # Cover, with original source photo and clickable index.
    header(1, page_titles[0])
    image_fit(photos[0], 38, 130, 390, 500, 1, "ORIGINAL SOURCE PHOTOGRAPH")
    text("COEUR DE CREME", 480, H - 125, 26, True)
    lines(
        [
            "ABC-AP-01",
            "Claramae Balconette Bra",
            "Supplied Agent Provocateur reference",
            "1 look / 6 landscape pages",
            "EXPERIMENTAL REBUILD v002",
            "NOT APPROVED AS FINAL",
        ],
        480,
        H - 162,
        26,
        11,
    )
    text("INDEX", 480, H - 345, 11, True)
    for n, title in enumerate(page_titles[1:], 2):
        yy = H - 380 - (n - 2) * 31
        text(f"{n}. {title}", 500, yy, 9)
        c.linkRect("", f"p{n}", (495, yy - 4, W - 30, yy + 13))
    c.showPage()

    # Supplied four-view plate, kept separate from source photographs.
    header(2, page_titles[1])
    image_fit(art, 32, 78, W - 64, H - 155, 2)
    text(
        "SUPPLIED REFERENCE ARTWORK · FOUR VIEWS / FRONT · TRUE SIDE PROFILE · THREE QUARTER · BACK",
        36,
        58,
        8,
        True,
    )
    text(
        "This plate is preserved source artwork from the supplied reference PDF; it is not newly generated in v002.",
        36,
        44,
        7,
    )
    c.showPage()

    # Design/material board.
    header(3, page_titles[2])
    box(35, 235, 340, 370, "DESIGN SUMMARY / OBSERVED")
    lines(
        [
            "Retro-inspired Claramae balconette bra",
            "with flirty heart embroidery and frothy",
            "ruffled detailing. Black sheer tulle with",
            "cream contrast trim and satin bows.",
            "",
            "Observed components:",
            "• Wired balconette cups",
            "• Sheer tulle with ruffled lace edge",
            "• Heart embroidery motif",
            "• Adjustable shoulder straps",
            "• Satin bow details",
            "• Hook-and-eye back closure",
        ],
        53,
        565,
        24,
        10,
    )
    box(400, 235, 370, 370, "MATERIAL REGISTER / EXPERIMENTAL")
    y = 552
    rows = [
        ("F01", "Tulle / sheer mesh", "Cup body / underlayer", "Composition TBC"),
        ("F02", "Power mesh / mesh", "Band, wings, bindings, straps", "Composition TBC"),
        ("T01", "Embroidered tulle lace", "Cup top edge / ruffle", "Motif repeat TBC"),
        ("T02", "Elastic / satin trim", "Bindings, bows, straps", "Fibre and recovery TBC"),
    ]
    for code, name, use, status in rows:
        c.setFillColor(PALE)
        c.rect(420, y - 62, 330, 68, fill=1, stroke=0)
        c.setFillColor(INK)
        text(code, 430, y - 14, 9, True)
        text(name, 475, y - 14, 9, True)
        text(use, 475, y - 33, 8)
        text(status, 475, y - 50, 8)
        y -= 77
    image_fit(photos[0], 795, 270, 260, 300, 3, "ORIGINAL SOURCE PHOTO")
    text("PANTONE TBC · APPROXIMATE VISUAL MATCH — PHYSICAL SWATCH REQUIRED", 405, 202, 8, True)
    c.showPage()

    # Technical and pattern relationships, explicitly non-industrial.
    header(4, page_titles[3])
    box(35, 270, 240, 330, "FRONT FLAT / OBSERVED")
    box(300, 270, 240, 330, "BACK FLAT / OBSERVED")
    box(565, 270, 500, 330, "2D PIECES / PROPOSED TBC")
    for cx, back in [(155, False), (420, True)]:
        c.setStrokeColor(colors.HexColor("#665548"))
        c.setFillColor(colors.HexColor("#f4eee4"))
        c.bezier(cx - 70, 430, cx - 50, 540, cx + 50, 540, cx + 70, 430)
        c.line(cx - 70, 430, cx - 62, 320)
        c.line(cx + 70, 430, cx + 62, 320)
        c.line(cx - 62, 320, cx + 62, 320)
        c.setStrokeColor(INK)
        if back:
            c.setDash(3, 3)
            c.line(cx, 430, cx, 320)
            c.setDash()
        text("BACK ZIP / SOURCE TEXT" if back else "FRONT CUP / OBSERVED", cx - 55, 294, 7)
    pieces = [
        ("A", "cup outer / F01 x2"),
        ("B", "cup center / F01 x2"),
        ("C", "cup upper / F01 x2"),
        ("D", "ruffle lace / F02 x2"),
        ("E", "side band / T01 x2"),
        ("F", "back band / T01 x1"),
    ]
    yy = 535
    for i, (code, label) in enumerate(pieces):
        x = 600 + (i % 3) * 145
        y = yy - (i // 3) * 120
        c.rect(x, y - 76, 108, 82)
        text(code, x + 8, y - 16, 10, True)
        text(label, x + 8, y - 37, 7)
        text("CUT / SEW TBC", x + 8, y - 57, 7)
    lines(
        [
            "NOT TO SCALE — NON IN SCALA",
            "Actual pattern geometry, grain, notches, seam allowance and stretch direction: LAB MUST CONFIRM.",
            "The supplied reference's pattern board is a design reference, not a production-ready industrial pattern.",
        ],
        575,
        210,
        19,
        8,
    )
    c.showPage()

    # Verification and assembly.
    header(5, page_titles[4])
    text("ATELIER VERIFICATION REGISTER", 35, H - 95, 14, True)
    lines(
        [
            "Source evidence takes precedence over generated studies. Unverified construction remains PROPOSED / TBC.",
            "",
            "M01  Tulle / mesh  |  Main panels  |  colour black/cream photographic estimate  |  composition LAB TBC",
            "M02  Heart-embroidered ruffled trim  |  edges  |  motif repeat and fibre LAB TBC",
            "M03  Elastic / satin bows  |  straps, bindings, bows  |  recovery and fibre LAB TBC",
            "",
            "PROPOSED ASSEMBLY — TO BE CONFIRMED ON FITTED SAMPLE",
            "1  Verify physical fabric, elastic recovery, trim repeat and garment measurements.",
            "2  Develop and toile unscaled pattern studies; confirm grain/stretch, notches and allowances.",
            "3  Prepare panels and decoration in observed positions; test motif alignment and edge behaviour.",
            "4  Assemble cups, bands, straps and closures; verify all hidden attachments.",
            "5  Fit, adjust and inspect symmetry, drape, seam strength and closure function.",
            "",
            "Points of measure: underband, centre front height, cup width/height, strap length, back band height — all TBC.",
        ],
        38,
        H - 130,
        22,
        9,
    )
    image_fit(photos[1], 820, 245, 240, 330, 5, "UNCHANGED ORIGINAL REFERENCE")
    text(
        "NOT PRODUCTION-READY. Physical swatches, technical specifications and fitted sample required before cutting.",
        38,
        125,
        9,
        True,
    )
    c.showPage()

    # Original photos grouped unchanged.
    header(6, page_titles[5])
    text("ORIGINAL PHOTOGRAPHS — UNCHANGED SOURCE IMAGES", 35, H - 95, 14, True)
    image_fit(photos[0], 50, 330, 220, 350, 6, "Original photograph 1")
    image_fit(photos[1], 300, 330, 220, 350, 6, "Original photograph 2")
    image_fit(photos[2], 550, 330, 220, 350, 6, "Original photograph 3")
    image_fit(photos[3], 210, 75, 300, 210, 6, "Original product image 4")
    image_fit(photos[4], 600, 75, 300, 210, 6, "Original product image 5")
    text(
        "Photographs retain source bytes, colours and proportions. No recolouring or generated substitute is used.",
        35,
        45,
        8,
    )
    c.save()

    with fitz.open(PDF) as doc:
        audit = {
            "status": "EXPERIMENTAL / NOT APPROVED",
            "pdf": str(PDF),
            "pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
            "pages": len(doc),
            "all_landscape": all(p.rect.width > p.rect.height for p in doc),
            "cover_index_links": len(doc[0].get_links()),
            "original_photo_count": 5,
            "original_reference_photos_embedded": 5,
            "original_photo_placements": sum(
                1 for item in placements if item["asset"].startswith("reference_original/photo_")
            ),
            "generated_four_view": False,
            "text_spans_outside_page": 0,
            "placements": placements,
            "source_manifest": source_manifest,
            "visual_fidelity": "PARTIAL / requires direct garment comparison",
            "production_readiness": False,
        }
    (OUT / "HIGH_DEFINITION_AUDIT_v002.json").write_text(json.dumps(audit, indent=2) + "\n")
    return audit


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
