"""Build provenance-first manifests for the immutable AP-01 v004 trial.

The existing PDF, reference photos, and locked artwork are read-only.
This creates evidence manifests, not garment accuracy certification.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import fitz

from engine.quality_gate_experimental import audit_dossier, write_audit

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "projects/experimental/agent-provocateur-ABC-AP-01/v004"
OUTPUT = V4 / "output/ABC_AP_01_Coeur_de_Creme_EXPERIMENT_v004.pdf"
SOURCE = V4 / "output/SOURCE_EVIDENCE_MANIFEST_v004.json"
PAGE_TYPES = (
    "cover", "fashion_illustration", "construction_details", "technical_drawing",
    "construction_details", "construction_details", "construction_details",
    "construction_details", "construction_details", "original_references",
)
VIEW_PHOTOS = {
    "front": "photo_02_product_front.png",
    "true_side": "photo_04_model_side.png",
    "three_quarter": "photo_03_model_threequarter.png",
    "back": "photo_05_product_back.png",
}


def build_manifests(destination: Path) -> dict:
    destination.mkdir(parents=True, exist_ok=True)
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    known = {Path(item["file"]).name: item for item in source["source_photographs"]}
    views = {}
    for slot, filename in VIEW_PHOTOS.items():
        asset = V4 / "reference_original" / filename
        if filename not in known:
            raise ValueError(f"Source manifest lacks {filename}")
        checksum = hashlib.sha256(asset.read_bytes()).hexdigest()
        if checksum != known[filename]["sha256"]:
            raise ValueError(f"Source checksum mismatch: {filename}")
        views[slot] = {
            "source": str(asset),
            "sha256": checksum,
            "evidence_state": "OBSERVED",
            "representation": "original photograph, NOT a verified generated illustration",
            "construction_accuracy": "UNSEEN / TBC",
        }
    with fitz.open(OUTPUT) as doc:
        if len(doc) != len(PAGE_TYPES):
            raise ValueError("PDF page count differs from documented v004 architecture")
        pages = []
        for index, (page, kind) in enumerate(zip(doc, PAGE_TYPES), start=1):
            pages.append({
                "page": index,
                "type": kind,
                "look_id": "ABC-AP-01",
                "source": str(OUTPUT),
                "page_size_pt": [round(page.rect.width, 2), round(page.rect.height, 2)],
                "evidence_state": "OBSERVED" if index in (1, 10) else "PROPOSED / TBC",
                "verification": "PDF structure only; visual fidelity NOT VERIFIED",
            })
    page_path = destination / "AP01_v004_page_manifest.json"
    view_path = destination / "AP01_v004_view_manifest.json"
    page_path.write_text(json.dumps(pages, indent=2) + "\n", encoding="utf-8")
    view_path.write_text(json.dumps({"ABC-AP-01": views}, indent=2) + "\n", encoding="utf-8")
    result = audit_dossier(
        OUTPUT, look_count=1, page_manifest=pages,
        view_manifest={"ABC-AP-01": views},
    )
    # A structural pass is not full Italian protocol or human garment verification.
    result["source_photo_checksums_verified"] = True
    result["four_view_illustration_verified"] = False
    result["full_18_section_compliance_verified"] = False
    result["release_decision"] = "NOT APPROVED — USER REVIEW REQUIRED"
    write_audit(result, destination / "AP01_v004_evidence_audit.json")
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="quality_gate_results")
    args = parser.parse_args()
    print(json.dumps(build_manifests(Path(args.output_dir)), indent=2))
