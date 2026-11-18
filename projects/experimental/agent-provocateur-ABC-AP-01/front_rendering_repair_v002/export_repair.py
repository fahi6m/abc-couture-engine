"""Re-export the approved-for-review geometry without redesigning it.

One Inkscape/Cairo export builds the complete comparison page. No MuPDF SVG
conversion or grafted PDF forms are used to assemble the deliverable.
"""

import base64
import copy
import hashlib
import json
import os
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "front_accuracy_gate_v001"
SOURCE = ROOT.parent / "v004/reference_original/photo_02_product_front.png"
SVG = ROOT / "Claramae_FRONT_RECONSTRUCTION_v002.svg"
PNG = ROOT / "Claramae_FRONT_PREVIEW_v002.png"
PDF = ROOT / "Claramae_FRONT_SOURCE_COMPARISON_v002.pdf"
NS = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", NS)
ET.register_namespace("xlink", XLINK)
ENV = dict(
    os.environ,
    XDG_CONFIG_HOME="/tmp/abc-front-render-config",
    XDG_CACHE_HOME="/tmp/abc-front-render-cache",
)


def run(args, log):
    result = subprocess.run(args, env=ENV, capture_output=True, text=True)
    (ROOT / log).write_text(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f"{args[0]} exited {result.returncode}; see {log}")


def create_page():
    w, h = 1190.5511811, 841.8897638
    page = ET.Element(
        f"{{{NS}}}svg", {"width": "420mm", "height": "297mm", "viewBox": f"0 0 {w} {h}"}
    )

    def node(name, attrs, text=None, parent=page):
        n = ET.SubElement(parent, f"{{{NS}}}{name}", {k: str(v) for k, v in attrs.items()})
        n.text = text
        return n

    node("rect", dict(x=0, y=0, width=w, height=h, fill="white"))

    def text(s, x, y, size=9, bold=False):
        node(
            "text",
            {
                "x": x,
                "y": y,
                "font-family": "DejaVu Sans",
                "font-size": size,
                "font-weight": "bold" if bold else "normal",
                "fill": "#282623",
            },
            s,
        )

    text("CLARAMAE / FRONT RENDERING REPAIR", 32, 36, 20, True)
    text(
        "ABC-AP-01 | v002 export | Existing reconstruction preserved | EXPERIMENTAL / APPROVAL WITHHELD",
        33,
        55,
        10,
    )
    node(
        "path",
        {"d": f"M32 68 H{w - 32}", "stroke": "#282623", "stroke-width": ".6", "fill": "none"},
    )
    text("ORIGINAL PRODUCT PHOTOGRAPH / UNCHANGED", 35, 91, 10, True)
    text("EDITABLE VECTOR / SAME GEOMETRY AS SVG", 610, 91, 10, True)
    y = h - (266 + 540 * 342 / 408)
    node(
        "image",
        {
            "x": 35,
            "y": y,
            "width": 540,
            "height": 540 * 342 / 408,
            f"{{{XLINK}}}href": "data:image/png;base64,"
            + base64.b64encode(SOURCE.read_bytes()).decode(),
        },
    )
    art = ET.parse(SVG).getroot()
    drawing = node(
        "svg",
        {
            "x": 610,
            "y": y,
            "width": 540,
            "height": 540 * 342 / 408,
            "viewBox": "0 0 408 342",
            "overflow": "hidden",
        },
    )
    for child in art:
        drawing.append(copy.deepcopy(child))
    evidence = json.loads((OLD / "evidence_and_checksums.json").read_text())
    for i, feat in enumerate(evidence["features"]):
        x = 35 + (i // 5) * 575
        baseline = h - (241 - (i % 5) * 39)
        text(f"{feat['id']}  {feat['feature']} / {feat['evidence']}", x, baseline, 8.5, True)
        detail = feat["limitation"]
        if len(detail) > 92:
            split = detail.rfind(" ", 0, 92)
            text(detail[:split], x, baseline + 12, 8)
            text(detail[split + 1 :], x, baseline + 23, 8)
        else:
            text(detail, x, baseline + 12, 8)
    text(
        "Unchanged source image: 408 x 342 pixels. Enlarged for inspection. Garment accuracy remains PARTIAL.",
        35,
        h - 32,
        8,
    )
    text(
        "NOT TO SCALE. Hidden construction, material composition and measurements: LAB MUST CONFIRM.",
        35,
        h - 20,
        8,
    )
    layout = ROOT / "export_layout.svg"
    ET.ElementTree(page).write(layout, encoding="utf-8", xml_declaration=True)
    return layout


def build():
    if any(p.exists() for p in (SVG, PNG, PDF)):
        raise FileExistsError("Existing repair outputs are preserved; use a new version")
    shutil.copy2(OLD / "Claramae_FRONT_RECONSTRUCTION.svg", SVG)
    run(
        [
            "inkscape",
            str(SVG),
            "--export-type=png",
            f"--export-filename={PNG}",
            "--export-width=3264",
            "--export-background=white",
            "--export-background-opacity=1",
        ],
        "inkscape_png.log",
    )
    layout = create_page()
    run(
        [
            "inkscape",
            str(layout),
            "--export-type=pdf",
            f"--export-filename={PDF}",
            "--export-area-page",
            "--export-pdf-version=1.5",
        ],
        "inkscape_pdf.log",
    )
    # These are independent of Inkscape's PNG renderer and of the PDF writer.
    run(
        [
            "pdftoppm",
            "-r",
            "144",
            "-singlefile",
            "-png",
            str(PDF),
            str(ROOT / "PDF_RENDER_POPPLER"),
        ],
        "poppler_render.log",
    )
    run(
        [
            "gs",
            "-dSAFER",
            "-dBATCH",
            "-dNOPAUSE",
            "-sDEVICE=png16m",
            "-r144",
            f"-sOutputFile={ROOT}/PDF_RENDER_GHOSTSCRIPT.png",
            str(PDF),
        ],
        "ghostscript_render.log",
    )
    print(
        json.dumps(
            {
                "svg_identical_to_v001": SVG.read_bytes()
                == (OLD / "Claramae_FRONT_RECONSTRUCTION.svg").read_bytes(),
                "artwork_geometry": "unchanged",
                "sha256": {
                    p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (SVG, PNG, PDF)
                },
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    build()
