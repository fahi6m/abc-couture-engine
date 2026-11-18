"""Measured QC for the revised source-backed pilot."""

import hashlib
import json
from pathlib import Path

import fitz
from PIL import Image

from .revised_pilot import build_revised

ROOT = Path(__file__).parents[1] / "projects/dg-cocktail-evening-2026"
GARMENT = ROOT / "garments/03_F623MTILME4N0000"
OUT = ROOT / "output"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_reports() -> None:
    OUT.mkdir(exist_ok=True)
    pdf = OUT / "ABC_Couture_DG_F623MTILME4N0000_REVISED.pdf"
    placements = build_revised(GARMENT, pdf)
    document = fitz.open(pdf)
    page_count = len(document)
    landscape = all(p.rect.width > p.rect.height for p in document)
    links = len(document[0].get_links())
    images = [len(p.get_images(full=True)) for p in document]
    fonts = sorted({f[3] for p in document for f in p.get_fonts(full=True)})
    text_outside = []
    for index, page in enumerate(document, 1):
        for block in page.get_text("blocks"):
            if block[6] != 0:
                continue
            x0, y0, x1, y1 = block[:4]
            if x0 < 0 or y0 < 0 or x1 > page.rect.width or y1 > page.rect.height:
                text_outside.append({"page": index, "bbox": block[:4]})
    min_ppi = min(min(p["effective_ppi"]) for p in placements)
    under_300 = [p for p in placements if min(p["effective_ppi"]) < 300]
    hd = {
        "source": "Native source PDF images and native generated image; no upscaling",
        "source_pdf_pages": 5,
        "source_pdf_sha256": digest(ROOT / "source/DG_Cocktail_Evening_Online_2026.pdf"),
        "revised_pdf_sha256": digest(pdf),
        "pages": page_count,
        "landscape": landscape,
        "cover_index_links": links,
        "embedded_images_by_page": images,
        "fonts": fonts,
        "font_embedding": "Base PDF fonts; no custom font embedded. Embedding gate open.",
        "text_outside_page": text_outside,
        "placements": placements,
        "minimum_effective_ppi": min_ppi,
        "raster_placements_below_300_ppi": under_300,
        "ppi_gate": "OPEN" if under_300 else "PASS",
        "visual_clipping_review": "Pages 1-8 rendered and inspected; study-box overflow corrected.",
        "quality_status": "PARTIAL",
    }
    (OUT / "HIGH_DEFINITION_AUDIT.json").write_text(
        json.dumps(hd, indent=2) + "\n", encoding="utf-8"
    )
    assets = []
    for kind, folder in (
        ("original_pdf_embed", GARMENT / "reference"),
        ("account_tool_generated", GARMENT / "generated"),
    ):
        for path in sorted(folder.glob("*")):
            if not path.is_file():
                continue
            with Image.open(path) as image:
                dimensions = list(image.size)
            assets.append({
                "path": str(path), "kind": kind, "native_px": dimensions,
                "sha256": digest(path),
                "status": "OBSERVED" if kind == "original_pdf_embed" else "PROPOSED / TBC",
                "source": "supplied PDF page 3" if kind == "original_pdf_embed"
                else "Codex account-level image tool, source PDF page 3 references",
            })
    (OUT / "REVISED_ASSET_PROVENANCE.json").write_text(
        json.dumps({"assets": assets}, indent=2) + "\n", encoding="utf-8"
    )

    # One traceable checkpoint for each source section, with focused subchecks
    # for the main deliverable gates. PASS describes only the cited evidence.
    rows = [
        (1, "One look; correct garment type and source order", "PARTIAL", "PDF p1; source PDF p3", "Add other looks only on explicit batch instruction."),
        (2, "Cover plus four plates; supplementary space", "PASS", "PDF pp1-8", "Retain eight-page layout."),
        (3, "Plate order, numbering and clickable index", "PASS", "PDF pp1-8; seven index links", "Recheck links after layout changes."),
        (4, "Recognizable original visual cover and counts", "PASS", "PDF p1; product_front.jpeg", "Retain original image provenance."),
        (5, "Four complete couture views on one page", "PARTIAL", "PDF p2; generated 1536x1024 asset", "Verify anatomy/garment fidelity with real side view; improve native PPI."),
        (6, "Flats, separate pattern pieces and cut/sew data", "PARTIAL", "PDF pp3,6", "Atelier to confirm true pieces, grain, seams, notches and allowances."),
        (7, "Enlarged construction, zip, assembly and accessories", "PARTIAL", "PDF p4", "Confirm hidden zip/hem/sequin attachment; add evidenced accessory details."),
        (8, "All six original photographs", "PASS", "PDF pp5,8; six unique reference images", "Preserve original extracted bytes."),
        (9, "Additional pages for legibility", "PASS", "PDF pp6-8", "Add further pages if confirmed detail expands."),
        (10, "Original-garment fidelity", "PARTIAL", "PDF pp2-5 vs source p3", "Compare against new true-side and close garment references."),
        (11, "Ink/Copic-style adult model, consistent figure", "PARTIAL", "PDF p2; visual review", "Obtain style approval; native resolution below 300 PPI."),
        (12, "Transparency and coverage layers", "BLOCKED", "Source p3 does not reveal inner layers", "Inspect garment and confirm lining/coverage."),
        (13, "Distinct material and surface detail studies", "PARTIAL", "PDF pp4,7,8", "Lab confirm base textile, sequin composition and attachment."),
        (14, "Platform footwear and separate accessory studies", "PARTIAL", "PDF p2 labels proposed platforms", "Create separate accessory drawings from stronger references."),
        (15, "Complete coded fabric/trim/colour register", "PARTIAL", "PDF p7, F01/F02/T01/T02", "Physical swatch, lab composition, complete physical specs."),
        (16, "Evidence labels, measurements and sample QC", "PARTIAL", "PDF pp3,4,6,7", "Atelier measurements and fitting required."),
        (17, "Native resolution, layout and aspect ratio", "PARTIAL", "HIGH_DEFINITION_AUDIT.json", "Replace low-PPI native assets; embed custom fonts if required."),
        (18, "Final visual and technical delivery QC", "PARTIAL", "PDF pp1-8; QC reports", "Close fidelity, technical and HD gates before final approval."),
    ]
    rows.extend([
        (5, "Same adult model, true profile, complete figures and four view labels", "PARTIAL", "PDF p2; visual inspection", "Confirm exact consistency with independent view comparison."),
        (6, "Distinct cutting/stitch lines, notches, matching edges and grain", "PARTIAL", "PDF p6; all labelled TBC", "Draft from measured sample; obtain atelier approval."),
        (6, "Drape, fabric enlargement and original front thumbnail", "PARTIAL", "PDF pp3,6", "Add verified drape construction and enlarged source detail."),
        (7, "Seams, hem, sequin application, zip components and attachment", "PARTIAL", "PDF p4 vector callouts", "Inspect garment internals and draw verified sectional details."),
        (7, "Numbered assembly and sample inspection points", "PARTIAL", "PDF p4 proposed sequence", "Confirm actual order and test operations in atelier."),
        (8, "Reference image identity, labeling and unaltered bytes", "PASS", "PDF pp5,8; REVISED_ASSET_PROVENANCE.json", "Preserve source files and source-page mapping."),
        (10, "Silhouette, neckline, length, volume and drape fidelity", "PARTIAL", "PDF pp2,3 vs original page 3", "Compare with full side reference and physical sample."),
        (11, "Fine ink and Copic-style rendering on white", "PARTIAL", "PDF p2; account-level generated image", "Obtain approved ABC style comparison; increase native resolution."),
        (13, "Sequin distribution, surface and attachment evidence", "PARTIAL", "PDF pp4,7,8", "Source supports sparkle only; lab confirm attachment and base."),
        (14, "Pole-dance platforms labelled ADDED STYLING / PROPOSED", "PASS", "PDF p2", "Retain styling label; accessories still need separate studies."),
        (15, "Codes, locations, texture, colour and sources", "PARTIAL", "PDF p7", "Add physical swatches and confirmed material structure."),
        (15, "Fibre %, Pantone system, weight, stretch and recovery", "BLOCKED", "PDF p7, all TBC", "Lab/supplier confirmation and measured swatches required."),
        (17, "300 effective PPI where native source permits", "PARTIAL", "HIGH_DEFINITION_AUDIT.json", "Obtain higher native sources and tool output; no upscaling."),
        (17, "White landscape pages, margins, vector lines and legible labels", "PASS", "PDF pp1-8; visual inspection", "Reinspect after any content change."),
        (18, "Index links, page count and source photos", "PASS", "PDF p1 links; pp5,8 photos", "Revalidate after export."),
        (18, "Four-view fidelity, technical completeness and final approval", "BLOCKED", "VISUAL_FIDELITY_REPORT.md", "Close open evidence and HD gates before approval."),
    ])
    matrix = [
        "# ABC Protocol compliance matrix — revised pilot", "",
        "Source: original Italian ABC Protocol, sections 1–18. Pilot: F623MTILME4N0000.",
        "Structural PDF validity does not imply visual or technical approval.", "",
        "| § | Source requirement / checkpoint | Status | PDF page / evidence | Exact corrective action |",
        "|---:|---|---|---|---|",
    ]
    for number, requirement, status, evidence, correction in sorted(rows, key=lambda row: row[0]):
        matrix.append(f"| {number} | {requirement} | {status} | {evidence} | {correction} |")
    matrix.extend([
        "", "Additional gates: each original image is byte-preserved in the reference folder;",
        "native raster placement and effective PPI are recorded in HIGH_DEFINITION_AUDIT.json.",
        "Cutting, seam allowances, lining, fibre composition, Pantone and hidden zip details are TBC.",
    ])
    (OUT / "ABC_PROTOCOL_COMPLIANCE_MATRIX.md").write_text(
        "\n".join(matrix) + "\n", encoding="utf-8"
    )
    (OUT / "VISUAL_FIDELITY_REPORT.md").write_text(
        "# Visual fidelity review\n\n"
        "Status: **PARTIAL / TBC**. Pages 1–8 were rendered and visually inspected. "
        "The garment's black sequin surface, short fitted silhouette, asymmetric "
        "neckline and diagonal drape are visible in the original photographs and "
        "appear in the generated sheet. The four figures are complete, aligned, "
        "and the side profile is distinct from the three-quarter view.\n\n"
        "The available references contain front and back but no true side. The "
        "side/three-quarter geometry and drape construction therefore remain "
        "PROPOSED / TBC. Figure identity and exact sequin distribution are not "
        "verified pixel for pixel. The generated sheet is 1536 × 1024 native "
        "pixels; no upscale was applied. Platform footwear is ADDED STYLING / "
        "PROPOSED. Visual fidelity is not a pass.\n", encoding="utf-8"
    )
    (OUT / "TECHNICAL_COMPLETENESS_REPORT.md").write_text(
        "# Technical completeness\n\n"
        "Status: **PARTIAL / TBC**. Vector flats and separate pattern feasibility "
        "cells are present on pages 3 and 6. Vector drape, sequin, zip and hem "
        "callouts and a numbered proposed assembly sequence are on page 4. "
        "The coded materials register is on page 7. These are study drawings, "
        "not cutting or stitch specifications.\n\n"
        "Missing confirmations: actual panel count and boundaries, notch "
        "positions, grain, seam allowances, lining, support, zip components and "
        "direction, sequin attachment, fibre percentages, Pantone, measurements "
        "and physical swatch. The source images cannot establish these.\n",
        encoding="utf-8",
    )
    checks = {
        "pdf_integrity": page_count == 8,
        "landscape": landscape,
        "cover_clickable_index": links == 7,
        "original_references_in_pdf": images[4] == 4 and images[7] == 2,
        "text_inside_pages": not text_outside,
        "ppi_target": not under_300,
        "visual_fidelity": False,
        "technical_completeness": False,
    }
    (OUT / "VALIDATION_REPORT.md").write_text(
        "# Revised pilot validation\n\n"
        + "\n".join(f"- {k}: **{'PASS' if v else 'OPEN'}**" for k, v in checks.items())
        + f"\n\nMinimum measured effective PPI: {min_ppi}. "
        "PDF integrity is separate from visual and technical compliance.\n",
        encoding="utf-8",
    )
    (OUT / "ENGINE_CAPABILITY_REPORT.md").write_text(
        "# Engine capability — revised pilot\n\n"
        "Working: source PDF and image preservation, account-level image tool "
        "generation, vector study drawing, original-image layout, clickable "
        "index, page numbering, asset dimension/PPI accounting and PDF checks.\n\n"
        "Open: 300 effective PPI on every placement, verified four-view fidelity, "
        "production-ready pattern and construction, physical material and colour "
        "verification, embedded custom fonts and separate accessory drawings. "
        "The single-look pilot is not approved for batch production.\n",
        encoding="utf-8",
    )
    print(json.dumps({"pages": page_count, "links": links, "min_ppi": min_ppi,
                      "below_300": len(under_300), "checks": checks}, indent=2))
    document.close()


if __name__ == "__main__":
    make_reports()
