"""Render a source-traceable, page-by-page ABC owner review packet.

This is the visual inspection *work surface*, not a machine visual approval.
It keeps the Italian protocol, Claramae structure, garment source, and current
dossier separate. No existing output or input file is modified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageOps

PROTOCOL_SHA = "ecfa09248b1a90356d8e48c1c1e93df8cfd6ea2bff700806e98663c4af28d9f4"
CLARAMAE_SHA = "0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39"
CORPUS_SHAS = (
    "a575889c84dd376f76861cd42e806e9d267e5cbb918129502d011d083f01484f",
    "5714805e7ee93d28c0820ea00e46118be57e34d10192b3ef622478f89717772a",
)
PAGE_ROLES = (
    "cover / index", "four-view couture", "design / materials / flats",
    "workmanship / decoration", "patterns / assembly", "atelier register",
    "original photographs", "original photographs (continuation)",
)
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


class ReviewInputError(ValueError):
    pass


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _verified(path: Path, expected: str, label: str) -> dict:
    if not path.is_file() or digest(path) != expected:
        raise ReviewInputError(f"{label} is missing or differs from pinned source")
    with fitz.open(path) as pdf:
        return {"name": path.name, "sha256": expected, "pages": len(pdf)}


def _raster(page: fitz.Page, size: tuple[int, int]) -> Image.Image:
    scale = min(size[0] / page.rect.width, size[1] / page.rect.height)
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def _panel(canvas: Image.Image, image: Image.Image, bounds: tuple[int, int, int, int]) -> None:
    x1, y1, x2, y2 = bounds
    fitted = ImageOps.contain(image, (x2 - x1, y2 - y1), Image.Resampling.LANCZOS)
    canvas.paste(fitted, (x1 + (x2 - x1 - fitted.width) // 2,
                          y1 + (y2 - y1 - fitted.height) // 2))


def build_review_packet(*, dossier: Path, reference: Path, protocol: Path,
                        corpus: tuple[Path, Path], protocol_spec: Path,
                        source_dir: Path, output: Path) -> dict:
    if len(corpus) != 2:
        raise ReviewInputError("Exactly two corpus PDF parts are required")
    dossier, reference, protocol, protocol_spec, source_dir, output = map(
        lambda p: Path(p).resolve(),
        (dossier, reference, protocol, protocol_spec, source_dir, output))
    corpus = tuple(Path(p).resolve() for p in corpus)
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("Review output exists; use a new empty directory")
    if any(output == p or output.is_relative_to(p) for p in
           (source_dir, dossier, reference, protocol, protocol_spec, *corpus)):
        raise ReviewInputError("Review output must be separate from source files")
    if not dossier.is_file() or not source_dir.is_dir():
        raise ReviewInputError("Actual dossier PDF and garment source directory required")
    authorities = {
        "italian_protocol": _verified(protocol, PROTOCOL_SHA, "Italian protocol"),
        "claramae_structure": _verified(reference, CLARAMAE_SHA, "Claramae reference"),
        "visual_corpus": [_verified(p, sha, "53-page corpus part")
                          for p, sha in zip(corpus, CORPUS_SHAS)],
    }
    if (authorities["claramae_structure"]["pages"] != 6 or
            [p["pages"] for p in authorities["visual_corpus"]] != [28, 25]):
        raise ReviewInputError("Reference page counts differ from the six-page / 53-page contract")
    spec = json.loads(protocol_spec.read_text(encoding="utf-8"))
    sections = spec.get("sections", [])
    if spec.get("source_sha256") != PROTOCOL_SHA or [s.get("id") for s in sections] != list(range(1, 19)):
        raise ReviewInputError("18-section protocol mapping is incomplete or mismatched")
    photos = sorted(p for p in source_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES)
    if not photos:
        raise ReviewInputError("No actual garment source photographs")
    source = []
    for photo in photos:
        with Image.open(photo) as im:
            im.verify()
        with Image.open(photo) as im:
            dims = list(im.size)
        source.append({"name": photo.name, "sha256": digest(photo), "native_pixels": dims})
    with fitz.open(dossier) as pdf, fitz.open(reference) as model:
        if len(pdf) < 7:
            raise ReviewInputError("Dossier lacks cover plus six Claramae board roles")
        page_map = []
        for index, page in enumerate(pdf):
            if abs(page.rect.width - 1190.55) > 3 or abs(page.rect.height - 841.89) > 3:
                raise ReviewInputError(f"Dossier page {index + 1} is not A3 landscape")
            ref_index = None if index == 0 else min(index - 1, 5)
            role = PAGE_ROLES[index] if index < 6 else "original photographs"
            page_map.append({"dossier_page": index + 1, "role": role,
                             "reference_page": ref_index + 1 if ref_index is not None else None,
                             "text_present": bool(page.get_text().strip()),
                             "embedded_images": len(page.get_images(full=True)),
                             "visual_comparison": "PENDING_HUMAN_REVIEW"})
        output.mkdir(parents=True, exist_ok=True)
        preview_dir = output / "page_comparisons"
        preview_dir.mkdir()
        for index, page in enumerate(pdf):
            board = Image.new("RGB", (2200, 910), "#f6f5f2")
            draw = ImageDraw.Draw(board)
            label = f"DOSSIER {index + 1:02d}  |  {page_map[index]['role']}"
            draw.text((36, 24), label, fill="#19384b")
            ref_index = page_map[index]["reference_page"]
            draw.text((1120, 24), f"CLARAMAE {ref_index or 'NO COVER REFERENCE'}  |  structure only",
                      fill="#19384b")
            # Equal display widths preserve a meaningful comparison between
            # the A3 dossier and its A4 structural exemplar.
            _panel(board, _raster(page, (1040, 790)), (30, 72, 1070, 862))
            if ref_index:
                _panel(board, _raster(model[ref_index - 1], (1040, 790)),
                       (1120, 72, 2160, 862))
            board.save(preview_dir / f"page_{index + 1:02d}_comparison.png", optimize=True)
    audit = [{"section": s["id"], "title_it": s["title_it"],
              "status": "PENDING_EVIDENCE_REVIEW", "evidence": None}
             for s in sections]
    report = {
        "status": "OWNER_REVIEW_REQUIRED_NOT_APPROVED", "factory_ready": False,
        "dossier": {"name": dossier.name, "sha256": digest(dossier), "pages": len(page_map)},
        "authorities": authorities, "source_images": source,
        "page_comparisons": page_map, "protocol_18_sections": audit,
        "limitations": ["Page renders enable visual comparison but do not certify fidelity.",
                        "External photographs do not establish physical cut pieces or hidden construction.",
                        "Owner and atelier must record actual evidence before any section passes."],
    }
    (output / "review_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    rows = ["# ABC owner review packet", "", "**Status: owner review required; not factory ready.**", "",
            f"Dossier: `{dossier.name}` ({len(page_map)} A3 landscape pages).", "",
            "| Dossier page | Claramae page | Role | Review |", "|---:|---:|---|---|"]
    for item in page_map:
        rows.append(f"| {item['dossier_page']} | {item['reference_page'] or '—'} | "
                    f"{item['role']} | Pending visual comparison |")
    rows += ["", "Each `page_comparisons/` PNG puts the actual dossier page beside its structural example.",
             "The cover has no reference counterpart. Product details must come from the garment photographs.",
             "", "## Original garment images", "", "| File | SHA-256 | Native pixels |",
             "|---|---|---:|"]
    for item in source:
        rows.append(f"| {item['name']} | `{item['sha256']}` | "
                    f"{item['native_pixels'][0]} × {item['native_pixels'][1]} |")
    rows += ["", "## Italian protocol / 18 sections", "",
             "All sections remain pending evidence review. This report does not invent pass states.", "",
             "| No. | Original section | Status |", "|---:|---|---|"]
    for item in audit:
        rows.append(f"| {item['section']} | {item['title_it']} | Pending evidence review |")
    (output / "review_report.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return {"status": report["status"], "pages": len(page_map), "source_images": len(source),
            "comparisons": len(page_map), "output": str(output)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Render ABC dossier versus exact Claramae pages for owner review")
    for name in ("dossier", "reference", "protocol", "protocol-spec", "source-dir", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--corpus-part", action="append", required=True, type=Path,
                        help="Two PDF parts in order: pages 01–28 and 29–53")
    args = parser.parse_args()
    if len(args.corpus_part) != 2:
        parser.error("Exactly two --corpus-part inputs required")
    print(json.dumps(build_review_packet(
        dossier=args.dossier, reference=args.reference, protocol=args.protocol,
        corpus=tuple(args.corpus_part), protocol_spec=args.protocol_spec,
        source_dir=args.source_dir, output=args.output), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
