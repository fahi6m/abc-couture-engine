"""Validate the owner's exact six-page dossier structure reference.

This is a layout authority only. Product facts come from the current input and
the original Italian protocol remains the content authority.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
RELATIVE_PATH = Path("references/approved/ABC_AP01_Claramae_Original_6_Page_A4_Reference.pdf")
SHA256 = "0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39"
PAGE_ROLES = (
    "four_view_couture",
    "design_materials_flats",
    "workmanship_detail",
    "pattern_assembly",
    "atelier_register",
    "original_photographs",
)


class StructuralReferenceError(ValueError):
    pass


def validate(root: Path = ROOT) -> dict:
    source = root / RELATIVE_PATH
    if not source.is_file():
        raise StructuralReferenceError(f"Six-page structural reference missing: {source}")
    actual = hashlib.sha256(source.read_bytes()).hexdigest()
    if actual != SHA256:
        raise StructuralReferenceError("Six-page structural reference SHA-256 mismatch")
    with fitz.open(source) as pdf:
        if len(pdf) != 6:
            raise StructuralReferenceError("Six-page structural reference page count mismatch")
        pages = []
        for index, page in enumerate(pdf):
            rect = page.rect
            if abs(rect.width - 841.89) > 1 or abs(rect.height - 595.28) > 1:
                raise StructuralReferenceError(f"Structural reference page {index + 1} is not A4 landscape")
            heading = page.get_text().replace("\n", " ")
            if "ABC-AP-01" not in heading or f"{index + 1} / 6" not in heading:
                raise StructuralReferenceError(f"Structural reference page {index + 1} identity mismatch")
            spans = [span for block in page.get_text("dict")["blocks"]
                     if "lines" in block for line in block["lines"] for span in line["spans"]]
            image_bounds = []
            for image in page.get_images(full=True):
                for box in page.get_image_rects(image[0]):
                    image_bounds.append([round(n, 1) for n in box])
            pages.append({"page": index + 1, "role": PAGE_ROLES[index],
                          "images": len(page.get_images(full=True)),
                          "image_bounds_pt": image_bounds,
                          "text_size_range_pt": [round(min(s["size"] for s in spans), 1),
                                                 round(max(s["size"] for s in spans), 1)],
                          "width_pt": round(rect.width, 2), "height_pt": round(rect.height, 2)})
    return {"status": "EXACT_SIX_PAGE_REFERENCE_VERIFIED", "sha256": actual,
            "path": str(RELATIVE_PATH), "pages": pages,
            "scope": "layout and technical presentation; not current product identity"}


if __name__ == "__main__":
    import json
    print(json.dumps(validate(), indent=2))
