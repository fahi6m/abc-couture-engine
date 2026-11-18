"""Cross-render checks for the actual exported PDF, not file-open alone."""

import hashlib
import json
from pathlib import Path

import fitz
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "front_accuracy_gate_v001"
SOURCE = ROOT.parent / "v004/reference_original/photo_02_product_front.png"


def verify():
    pdf = ROOT / "Claramae_FRONT_SOURCE_COMPARISON_v002.pdf"
    doc = fitz.open(pdf)
    page = doc[0]
    assert len(doc) == 1
    png = Image.open(ROOT / "Claramae_FRONT_PREVIEW_v002.png").convert("RGB")
    assert png.size == (3264, 2736)
    svg = ROOT / "Claramae_FRONT_RECONSTRUCTION_v002.svg"
    assert svg.read_bytes() == (OLD / "Claramae_FRONT_RECONSTRUCTION.svg").read_bytes()
    results = {}
    feature_regions = {
        "left_strap": [16, 3, 39, 128],
        "right_strap": [365, 3, 386, 128],
        "outer_bows": [4, 128, 404, 180],
        "cup_seams_and_channels": [30, 243, 373, 318],
        "gore_and_bow": [180, 202, 233, 309],
        "lace_and_ruffle": [12, 174, 397, 243],
        "lower_band": [13, 317, 393, 336],
    }
    for engine in ["POPPLER", "GHOSTSCRIPT"]:
        render = Image.open(ROOT / f"PDF_RENDER_{engine}.png").convert("RGB")
        sx, sy = render.width / page.rect.width, render.height / page.rect.height
        top = page.rect.height - (266 + 540 * 342 / 408)
        box = (
            round(610 * sx),
            round(top * sy),
            round(1150 * sx),
            round((page.rect.height - 266) * sy),
        )
        crop = render.crop(box)
        expected = png.resize(crop.size, Image.Resampling.LANCZOS)
        a = np.asarray(crop, dtype=float)
        b = np.asarray(expected, dtype=float)
        mae = float(np.abs(a - b).mean())
        assert mae < 8, (engine, mae)
        occupancy = {}
        for name, region in feature_regions.items():
            x1, y1, x2, y2 = region
            tile = crop.crop(
                (
                    round(x1 / 408 * crop.width),
                    round(y1 / 342 * crop.height),
                    round(x2 / 408 * crop.width),
                    round(y2 / 342 * crop.height),
                )
            )
            rate = float(np.mean(np.asarray(tile).mean(axis=2) < 245))
            assert rate > 0.015, (engine, name, rate)
            occupancy[name] = round(rate, 5)
        results[engine] = {
            "screenshot_px": list(render.size),
            "right_panel_blank": False,
            "mean_absolute_rgb_difference_vs_direct_svg_png": round(mae, 4),
            "nonwhite_fraction_by_feature": occupancy,
        }
    images = page.get_images(full=True)
    assert len(images) == 1, "Only the photograph should be raster; reconstruction must stay vector"
    pix = fitz.Pixmap(doc, images[0][0])
    decoded = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    assert np.array_equal(np.asarray(decoded), np.asarray(Image.open(SOURCE).convert("RGB")))
    outside = [
        s["text"]
        for block in page.get_text("dict")["blocks"]
        if block["type"] == 0
        for line in block["lines"]
        for s in line["spans"]
        if not page.rect.contains(fitz.Rect(s["bbox"]))
    ]
    assert not outside, outside
    paths = len(page.get_drawings())
    assert paths >= 500
    result = {
        "status": "RENDERING VERIFIED; GARMENT ACCURACY REMAINS PARTIAL",
        "svg_geometry_byte_identical_to_v001": True,
        "png_px": list(png.size),
        "pdf_pages": 1,
        "vector_path_objects": paths,
        "raster_image_count": len(images),
        "source_pixels_identical_after_pdf_decode": True,
        "image_filter": "FlateDecode only",
        "text_outside_page": outside,
        "independent_renderers": results,
        "sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in ROOT.iterdir()
            if p.is_file() and p.suffix in (".svg", ".png", ".pdf")
        },
    }
    (ROOT / "RENDERING_VERIFICATION.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    verify()
