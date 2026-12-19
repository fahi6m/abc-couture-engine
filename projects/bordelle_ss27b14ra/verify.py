"""Render source/reference comparisons and verify the review package."""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree

import fitz
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "output"
PDF = OUT / "BORDELLE_SS27B14RA_A3_REVIEW_NOT_APPROVED.pdf"
REFERENCE = ROOT / "references/approved/ABC_AP01_Claramae_Original_6_Page_A4_Reference.pdf"
REF_HASH = "0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render(page, width):
    scale = width / page.rect.width
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def run():
    assert digest(REFERENCE) == REF_HASH
    ElementTree.parse(OUT / "BORDELLE_SS27B14RA_PAGE3_EDITABLE.svg")
    with fitz.open(PDF) as doc, fitz.open(REFERENCE) as reference:
        assert len(doc) == 7 and len(reference) == 6
        assert all(abs(p.rect.width-1190.55) < 1 and abs(p.rect.height-841.89) < 1 for p in doc)
        placements = []
        for number, page in enumerate(doc, 1):
            for item in page.get_image_info(xrefs=True):
                rect = fitz.Rect(item["bbox"])
                placements.append({"page": number, "native_px": [item["width"], item["height"]],
                                   "effective_ppi": round(min(item["width"]*72/rect.width,
                                                              item["height"]*72/rect.height), 1)})
            sheet = Image.new("RGB", (2200, 910), "#f6f4f3")
            d = ImageDraw.Draw(sheet)
            d.text((28, 18), f"BORDELLE DOSSIER PAGE {number}", fill="#31252c")
            d.text((1120, 18), f"OWNER REFERENCE PAGE {number-1 if number>1 else 'NO COVER ROLE'}", fill="#31252c")
            left = render(page, 1040)
            left.thumbnail((1040, 790))
            sheet.paste(left, (30, 72 + (790-left.height)//2))
            if number > 1:
                right = render(reference[number-2], 1040)
                right.thumbnail((1040, 790))
                sheet.paste(right, (1120, 72 + (790-right.height)//2))
            sheet.save(OUT / f"COMPARISON_{number:02d}.jpg", quality=92)
    for number in range(1, 9):
        original = HERE / "source" / next(p.name for p in (HERE / "source").iterdir()
                                           if p.name.startswith(f"{number:02d}_"))
        assert original.is_file() and digest(original) == next(
            x["sha256"] for x in json.loads((OUT / "SOURCE_MANIFEST.json").read_text())["source_images"]
            if x["file"] == original.name)
    report = {
        "product": "The Essentials Mesh Plunge Wire Bra / SS27B14RA",
        "source_sha256": digest(HERE / "Bordelle - Bras - 5no.pdf"),
        "reference_sha256": REF_HASH,
        "pages": 7,
        "pdf_valid": True,
        "svg_valid": True,
        "source_images_preserved": 8,
        "image_placements": placements,
        "proof_note": "300/600 DPI page renders do not increase source image detail.",
        "visual_parity": "PARTIAL",
        "technical_evidence": "PARTIAL",
        "dossier_integration": "PASS / standalone Bordelle dossier",
        "blocking_findings": [
            "Four illustrated couture views have not been completed or source-reviewed.",
            "Vector flats are simplified exterior studies; physical cut pieces, hidden layers and fit remain unverified.",
            "The reference has finer construction drawing, fabric rendering and editorial detail.",
        ],
        "owner_approval": False,
    }
    protocol = json.loads((ROOT / "protocol/protocol_spec.json").read_text())
    report["protocol_sections"] = [
        {"id": section["id"], "title_it": section["title_it"],
         "status": "PENDING_EVIDENCE_REVIEW"}
        for section in protocol["sections"]
    ]
    (OUT / "VISUAL_QC.json").write_text(json.dumps(report, indent=2) + "\n")
    package = OUT / "BORDELLE_SS27B14RA_REVIEW_PACKAGE.zip"
    with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(HERE.rglob("*")):
            if path.is_file() and path != package and "intake" not in path.parts and "__pycache__" not in path.parts:
                archive.write(path, path.relative_to(HERE))
    with zipfile.ZipFile(package) as archive:
        assert archive.testzip() is None
    print(json.dumps({"pages": 7, "photos": 8, "placements": len(placements),
                      "minimum_ppi": min(x["effective_ppi"] for x in placements),
                      "zip_entries": len(archive.namelist())}))


if __name__ == "__main__":
    run()
