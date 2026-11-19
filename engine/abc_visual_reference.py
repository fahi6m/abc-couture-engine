"""Read-only, hash-pinned 10-product visual reference corpus for ABC START.

The original Italian 18-section protocol remains authoritative. The 53-page
Agent Provocateur reference is a visual/technical design exemplar, NOT the
garment input, and seven of its ten looks are explicitly partial.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = Path("references/approved/ABC_AP_10_PRODUCT_VISUAL_CONTRACT.json")
PROTOCOL = Path("protocol/source/ABC_Protocol_original.pdf")
PROTOCOL_SHA = "ecfa09248b1a90356d8e48c1c1e93df8cfd6ea2bff700806e98663c4af28d9f4"
A3_LANDSCAPE = (1190.55, 841.89)
EXPECTED_STATES = {"FULL_EXEMPLAR", "FULL_APPEARING_EXEMPLAR", "PARTIAL"}


class VisualReferenceError(ValueError):
    """A permanent ABC design reference has changed, is absent or incomplete."""


def hash_file(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def validate_corpus(root: Path = ROOT) -> dict:
    """Verify canonical bytes and page mapping; do not certify visual fidelity."""
    root = Path(root).resolve()
    cfg_path = root / CONTRACT
    if not cfg_path.is_file():
        raise VisualReferenceError("ABC_VISUAL_REFERENCE_CONTRACT_MISSING")
    try:
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        raise VisualReferenceError("ABC_VISUAL_REFERENCE_CONTRACT_INVALID") from exc

    if cfg.get("schema_version") != 1:
        raise VisualReferenceError("ABC_REFERENCE_SCHEMA_INVALID")
    if not (root / PROTOCOL).is_file() or hash_file(root / PROTOCOL) != PROTOCOL_SHA:
        raise VisualReferenceError("UNCHANGED_ITALIAN_ABC_PROTOCOL_NOT_FOUND")
    if cfg["full_corpus"]["pages"] != 53 or len(cfg["full_corpus"]["parts"]) != 2:
        raise VisualReferenceError("ABC_REFERENCE_EXPECTED_53_PAGES_IN_TWO_PARTS")

    look_map = cfg.get("looks", [])
    if len(look_map) != 10 or [x.get("id") for x in look_map] != [
        f"ABC-AP-{i:02d}" for i in range(1, 11)
    ]:
        raise VisualReferenceError("ABC_REFERENCE_TEN_LOOK_MAPPING_INVALID")

    page_count = 0
    pages = []
    per_part = []
    for item in cfg["full_corpus"]["parts"]:
        relative = Path(item["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise VisualReferenceError("ABC_REFERENCE_UNSAFE_FILE_PATH")
        path = root / relative
        if not path.is_file():
            raise VisualReferenceError(f"ABC_REFERENCE_PDF_MISSING:{relative}")
        if hash_file(path) != item["sha256"]:
            raise VisualReferenceError(f"ABC_REFERENCE_PDF_CHANGED:{relative}")
        with fitz.open(path) as doc:
            if doc.is_encrypted or len(doc) != item["pages"]:
                raise VisualReferenceError(f"ABC_REFERENCE_PDF_INVALID_PAGE_COUNT:{relative}")
            for page in doc:
                if (
                    abs(page.rect.width - A3_LANDSCAPE[0]) > 3
                    or abs(page.rect.height - A3_LANDSCAPE[1]) > 3
                ):
                    raise VisualReferenceError("ABC_REFERENCE_NOT_A3_LANDSCAPE")
                pages.append({
                    "text": page.get_text("text"),
                    "image_instances": len(page.get_images(full=True)),
                })
            page_count += len(doc)
            per_part.append({"file":str(relative),"pages":len(doc),"sha256":item["sha256"]})

    if page_count != 53:
        raise VisualReferenceError("ABC_REFERENCE_MERGED_PAGE_COUNT_MISMATCH")
    used = set()
    partial = []
    exemplars = []
    for look in look_map:
        start, end = look["pages"]
        if start < 1 or end > page_count or start > end:
            raise VisualReferenceError("ABC_REFERENCE_LOOK_PAGE_RANGE_INVALID")
        if any(page in used for page in range(start, end + 1)):
            raise VisualReferenceError("ABC_REFERENCE_OVERLAPPING_LOOKS")
        used.update(range(start, end + 1))
        for pageno in range(start, end + 1):
            if look["id"] not in pages[pageno - 1]["text"]:
                raise VisualReferenceError(
                    f"ABC_REFERENCE_LOOK_HEADER_MISMATCH:{look['id']}:PAGE_{pageno}"
                )
        state = look["reference_state"]
        if state not in EXPECTED_STATES:
            raise VisualReferenceError("ABC_REFERENCE_STATE_INVALID")
        local_text = "\n".join(pages[p - 1]["text"] for p in range(start, end + 1))
        has_partial_notice = (
            "PARTIAL GENERATED SET" in local_text
            or "UNAVAILABLE GENERATED SHEETS" in local_text
        )
        if state == "PARTIAL":
            if not has_partial_notice:
                raise VisualReferenceError(f"ABC_REFERENCE_UNMARKED_PARTIAL:{look['id']}")
            partial.append(look["id"])
        else:
            if has_partial_notice:
                raise VisualReferenceError(f"ABC_REFERENCE_FALSE_COMPLETE_EXEMPLAR:{look['id']}")
            exemplars.append(look["id"])
        if not any(pages[p - 1]["image_instances"] for p in range(start, end + 1)):
            raise VisualReferenceError(f"ABC_REFERENCE_NO_IMAGE_EVIDENCE:{look['id']}")
    if used != set(range(1, page_count + 1)):
        raise VisualReferenceError("ABC_REFERENCE_UNMAPPED_PAGES")
    if partial != [f"ABC-AP-{i:02d}" for i in (2, 4, 6, 7, 8, 9, 10)]:
        raise VisualReferenceError("ABC_REFERENCE_PARTIAL_EXEMPLAR_LIST_CHANGED")
    if len(cfg.get("six_page_exemplar_layout", [])) != 6:
        raise VisualReferenceError("ABC_REFERENCE_SIX_BOARD_LAYOUT_MISSING")
    if cfg["six_page_exemplar_layout"][0]["role"] != "four_view_couture":
        raise VisualReferenceError("ABC_REFERENCE_FOUR_VIEWS_NOT_FIRST_EXEMPLAR_BOARD")
    if cfg["six_page_exemplar_layout"][-1]["role"] != "original_photographs":
        raise VisualReferenceError("ABC_REFERENCE_ORIGINAL_PHOTOS_NOT_LAST_EXEMPLAR_BOARD")
    if cfg["user_supplied_six_page_pdf"]["sha256"] != (
        "0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39"
    ):
        raise VisualReferenceError("ABC_REFERENCE_USER_SIX_PAGE_SOURCE_PROVENANCE_CHANGED")
    return {
        "status":"REFERENCE_CORPUS_VALIDATED_NOT_DOSSIER_APPROVED",
        "reference_id":cfg["reference_id"],
        "pages":page_count,"looks":len(look_map),
        "exemplar_looks":exemplars,"partial_looks":partial,
        "parts":per_part,
        "limitations":"Visual PDF structure and hashes verified. Generated artwork, source-fidelity, "
                      "factory-readiness, and owner approval are NOT automatically verified.",
    }



def assemble_corpus(destination: Path, root: Path = ROOT) -> dict:
    """Build ONE on-demand A3 53-page PDF from the permanent, verified two parts.

    Original Git reference files remain immutable. The combined PDF is a new
    convenient output with its own checksum, not claimed byte-identical to
    any historical or user-uploaded file.
    """
    report = validate_corpus(root)
    root = Path(root).resolve()
    destination = Path(destination).expanduser().resolve()
    if destination.exists():
        raise VisualReferenceError("ABC_REFERENCE_MERGE_REFUSES_TO_OVERWRITE")
    sources = [root / item["file"] for item in report["parts"]]
    if any(destination == source or destination.is_relative_to(source) for source in sources):
        raise VisualReferenceError("ABC_REFERENCE_MERGE_INVALID_DESTINATION")
    destination.parent.mkdir(parents=True, exist_ok=True)
    merged = fitz.open()
    try:
        for source in sources:
            with fitz.open(source) as part:
                merged.insert_pdf(part)
        if len(merged) != 53:
            raise VisualReferenceError("ABC_REFERENCE_MERGE_WRONG_PAGE_COUNT")
        merged.save(destination, garbage=4, deflate=True)
    finally:
        merged.close()
    with fitz.open(destination) as final:
        if len(final) != 53:
            raise VisualReferenceError("ABC_REFERENCE_MERGE_OUTPUT_FAILED")
    return {
        "status": "COMBINED_REFERENCE_CREATED_NOT_DOSSIER",
        "file": str(destination),
        "pages": 53,
        "sha256": hash_file(destination),
        "original_parts_unchanged": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify fixed 10-product ABC AP visual corpus (not final dossier certification)"
    )
    parser.add_argument("--root",type=Path,default=ROOT)
    parser.add_argument("--output",type=Path,default=None)
    parser.add_argument("--assemble",type=Path,default=None,
                        help="Create one standalone 53-page A3 reference PDF from verified immutable parts")
    args=parser.parse_args()
    try:
        report=assemble_corpus(args.assemble,args.root) if args.assemble else validate_corpus(args.root)
    except (VisualReferenceError, OSError, KeyError, TypeError) as exc:
        report={"status":"BLOCKED","reason":str(exc)}
    data=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    print(data,end="")
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(data,encoding="utf-8")
    return 0 if report["status"].startswith(("REFERENCE_CORPUS_VALIDATED", "COMBINED_REFERENCE_CREATED")) else 2


if __name__=="__main__":
    raise SystemExit(main())
