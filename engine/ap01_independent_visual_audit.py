"""Independent review gate for AP-01 v005; does not modify the existing dossier.

Produces an auditable page-contact-sheet, red-flag report and release decision.
Source photograph labels must not be mistaken for verified orthographic flats.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

from engine.ap01_v005_visual_qc import PDF_NAME


def audit_existing(directory):
    directory = Path(directory)
    pdf = directory / PDF_NAME
    qc = json.loads((directory / "ABC_AP01_v005_QC.json").read_text(encoding="utf8"))
    view_manifest = json.loads(
        (directory / "ABC_AP01_v005_View_Manifest.json").read_text(encoding="utf8")
    )["ABC-AP-01"]
    out = directory / "independent_qa"
    out.mkdir(exist_ok=True, parents=True)

    errors = []
    warnings = []
    images = []
    page_data = []

    with fitz.open(pdf) as doc:
        if len(doc) != 15:
            errors.append(f"EXPECTED_15_PAGES_ACTUAL_{len(doc)}")
        for index, page in enumerate(doc):
            page_number = index + 1
            if abs(page.rect.width - 1190.55) > 3 or abs(page.rect.height - 841.89) > 3:
                errors.append(f"PAGE_{page_number}_NOT_A3")
            pix = page.get_pixmap(matrix=fitz.Matrix(0.42, 0.42), alpha=False)
            image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            images.append(image)
            bbox_issues = []
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        if not span["text"].strip():
                            continue
                        x0, y0, x1, y1 = span["bbox"]
                        if x0 < -1 or y0 < -1 or x1 > page.rect.width + 1 or y1 > page.rect.height + 1:
                            bbox_issues.append(span["text"][:40])
            if bbox_issues:
                errors.append(f"PAGE_{page_number}_TEXT_OUT_OF_BOUNDS")
            page_data.append({
                "page": page_number, "page_size_pt": [round(page.rect.width, 2),
                                                      round(page.rect.height, 2)],
                "text_out_of_bounds": bbox_issues, "raster_images": len(page.get_images(full=True))
            })
        text_11 = doc[10].get_text()
        if "TRUE SIDE / WORN" in text_11:
            warnings.append({
                "code": "MISLEADING_ORTHOGRAPHIC_SIDE_LABEL",
                "location": "page 11 / source-view atlas",
                "finding": "Source is a model side-angle photograph, not a calibrated true-side technical drawing",
                "required_change": "Use SIDE ANGLE / WORN; retain true_side view requirement as UNVERIFIED"
            })
        if "NOT APPROVED" not in doc[-1].get_text():
            errors.append("FINAL_RELEASE_GUARDRAIL_ABSENT")

    source_slots = set(view_manifest)
    required = {"front", "true_side", "three_quarter", "back"}
    if source_slots != required:
        errors.append(f"VIEW_SLOTS_INVALID:{sorted(source_slots)}")

    # Source photo can show a side angle. It cannot, without separate geometric
    # verification, satisfy a true orthographic fashion illustration requirement.
    if view_manifest.get("true_side", {}).get("evidence_state") == "OBSERVED":
        warnings.append({
            "code": "TRUE_SIDE_EVIDENCE_OVERSTATED",
            "finding": "An OBSERVED side-angle photograph is mapped to the true_side illustration slot",
            "required_change": "Separate source viewpoint availability from verified illustration geometry"
        })

    source_stat = Counter(row["status"] for row in qc["protocol_18_sections"])
    if len(qc["protocol_18_sections"]) != 18:
        errors.append("ABC_18_SECTION_MATRIX_INCOMPLETE")
    if source_stat.get("BLOCKED", 0) or source_stat.get("PARTIAL", 0):
        warnings.append({
            "code": "ITALIAN_ABC_PROTOCOL_INCOMPLETE",
            "finding": f"{source_stat.get('PASS',0)} PASS / {source_stat.get('PARTIAL',0)} PARTIAL / {source_stat.get('BLOCKED',0)} BLOCKED",
            "required_change": "Keep experimental status; resolve only with source and, where needed, atelier evidence"
        })
    if qc.get("four_view_illustration_verified") is not False:
        errors.append("FOUR_VIEW_APPROVAL_MUST_BE_FALSE")
    if qc.get("placed_sources_below_300ppi", 0) > 0:
        warnings.append({
            "code": "INSUFFICIENT_SOURCE_PIXEL_DENSITY",
            "finding": f"{qc['placed_sources_below_300ppi']} placements below 300 effective PPI",
            "required_change": "Seek native higher-resolution source; never upscale and claim added detail"
        })
    if qc.get("release_decision") != "NOT APPROVED / USER REVIEW REQUIRED":
        errors.append("INCORRECT_RELEASE_DECISION")

    # Contact sheet is for the AI / reviewer to inspect every page, not a
    # surrogate for reference-matched fashion accuracy.
    if images:
        w, h = images[0].size
        contact = Image.new("RGB", (3*w, 5*(h+28)), (235, 234, 232))
        draw = ImageDraw.Draw(contact)
        for i, image in enumerate(images):
            x = (i % 3)*w
            y = (i // 3)*(h+28)
            contact.paste(image, (x, y+25))
            draw.text((x+10, y+7), f"PAGE {i+1:02d}", fill=(15, 15, 15))
        contact.save(out / "AP01_v005_15_PAGE_CONTACT_SHEET.png", optimize=True)

    decision = "BLOCKED" if errors or warnings else "REVIEW_PENDING"
    report = {
        "status": decision,
        "scope": "INDEPENDENT_AUDIT_OF_EXISTING_V005",
        "pdf": PDF_NAME,
        "pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
        "page_count": len(page_data),
        "source_photographs_checksum_verified": qc.get("source_checksums_verified"),
        "protocol_section_counts": dict(source_stat),
        "structural_integrity": "PASS" if not errors else "FAIL",
        "fidelity_verified": False,
        "true_orthographic_side_illustration_verified": False,
        "production_ready": False,
        "release": "NOT APPROVED",
        "errors": errors, "warnings": warnings,
        "pages": page_data
    }
    (out / "AP01_v005_INDEPENDENT_QUALITY_DECISION.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False)+"\n", encoding="utf8"
    )
    md = [
        "# Independent ABC AP-01 v005 review",
        "",
        "**Decision: BLOCKED / NOT APPROVED**",
        "",
        "A valid A3 PDF and 5 hashed source images do not establish garment fidelity.",
        "",
        f"- PDF: {len(page_data)} A3 pages; structural issues: {len(errors)}.",
        f"- Italian ABC: {source_stat.get('PASS',0)} PASS, {source_stat.get('PARTIAL',0)} PARTIAL, {source_stat.get('BLOCKED',0)} BLOCKED.",
        "- Four-view illustrated garment accuracy: NOT VERIFIED.",
        "- TRUE SIDE: image is model side-angle, not a verified orthographic technical projection.",
        "- Pattern dimensions, grading, internal construction: LAB / ATELIER MUST CONFIRM.",
        "- Review and approval: USER SIGN-OFF PENDING.",
        "",
        "## Machine-detected corrections",
    ]
    md += ["- "+w["code"]+": "+w["finding"] for w in warnings]
    md += ["", "Contact sheet: AP01_v005_15_PAGE_CONTACT_SHEET.png"]
    (out / "AP01_v005_READABLE_QC.md").write_text("\n".join(md)+"\n", encoding="utf8")
    return report


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="review_outputs")
    args = parser.parse_args()
    result = audit_existing(args.output_dir)
    print(json.dumps({
        "status": result["status"], "page_count": result["page_count"],
        "protocol": result["protocol_section_counts"],
        "warnings": [x["code"] for x in result["warnings"]],
        "errors": result["errors"]
    }, indent=2))
    if result["errors"]:
        raise SystemExit(2)
