"""Evidence-locked production work orders for the EXISTING ABC Couture Engine.

This is an executable bridge between ABC START intake and tool-assisted
illustration/technical production, NOT an automatic artwork generator.
Never substitutes source images, copies another garment's graphics, or
asserts that work was generated from incomplete references.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .abc_structural_reference import PAGE_ROLES, validate as validate_reference
from .artwork_lock import verify_locked_artwork

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_VIEWS = ("front", "true_side", "three_quarter", "back")


class ProductionHandoffError(ValueError):
    pass


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def prepare_production_jobs(manifest: dict, evidence_dir: Path, output_dir: Path,
                            *, root: Path = ROOT) -> list[Path]:
    """Generate independent six-role, eighteen-section Codex work orders.

    The illustration candidate slots stay MISSING until actual generated art
    is imported and reviewed. The immutable owner reference/style inputs are
    verified, not recopied or conflated with product photographs.
    """
    evidence_dir = Path(evidence_dir).resolve()
    output_dir = Path(output_dir).resolve()
    root = Path(root).resolve()
    ref = validate_reference(root)
    # Original repository artwork locks apply to style reference, not garment facts.
    if root != ROOT.resolve():
        raise ProductionHandoffError("Only the current ABC repository may supply locked artwork")
    style_path = verify_locked_artwork("abc_style_anchor").resolve()
    if not style_path.is_relative_to(root):
        raise ProductionHandoffError("Style reference escapes the ABC repository")
    spec_path = root / "protocol/protocol_spec.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    sections = spec.get("sections", [])
    if [x.get("id") for x in sections] != list(range(1, 19)):
        raise ProductionHandoffError("Original 18-section protocol mapping is invalid")
    looks = manifest.get("products", [])
    if not looks:
        raise ProductionHandoffError("No garment identified; cannot create a work order")
    ids = [look.get("look_id") for look in looks]
    if len(set(ids)) != len(ids) or not all(isinstance(i, str) and i.startswith("ABC-SRC-") for i in ids):
        raise ProductionHandoffError("Product identifiers are absent or duplicated")
    # All read operations and photo hashing precede writes. A partially missing
    # reference is never silently skipped, and another look is never copied.
    jobs = []
    for garment in looks:
        images = garment.get("original_images") or []
        if not images:
            raise ProductionHandoffError(garment["look_id"] + ": garment has no source photos")
        photo_records = []
        for entry in images:
            relative = entry.get("relative_path")
            if not isinstance(relative, str):
                raise ProductionHandoffError("Missing source image provenance path")
            photo = (evidence_dir / relative).resolve()
            if not photo.is_relative_to(evidence_dir) or not photo.is_file():
                raise ProductionHandoffError("Source photo missing or outside evidence directory")
            actual = _sha256(photo)
            if actual != entry.get("sha256"):
                raise ProductionHandoffError("Source photo hash mismatch: " + relative)
            photo_records.append({
                "relative_to_evidence": relative,
                "sha256": actual,
                "pixel_size": [entry.get("width_px"), entry.get("height_px")],
                "source_kind": entry.get("source_kind"),
                "source_page": entry.get("source_page"),
                "status": "SUPPLIED_SOURCE_BYTES_VERIFIED_NOT_WEBSITE_MASTER",
            })
        name = (garment.get("product_identity") or {}).get("name") or "TBC"
        job = {
            "schema_version": 1,
            "engine": "abc-couture-engine",
            "run_mode": "ABC_START_EXISTING_ENGINE",
            "look_id": garment["look_id"],
            "product_identity": garment.get("product_identity", {}),
            "source_pages": garment.get("page_numbers", []),
            "source_photographs": photo_records,
            "source_photo_count": len(photo_records),
            "source_evidence_folder": str(evidence_dir),
            "source_authority": "CURRENT_GARMENT_REFERENCE_ONLY",
            "style_authority": {
                "role": "ABC_DRAWING_LANGUAGE_ONLY_NEVER_GARMENT_EVIDENCE",
                "path": style_path.relative_to(root).as_posix(),
                "sha256": _sha256(style_path),
            },
            "structural_authority": {
                "path": ref["path"],
                "sha256": ref["sha256"],
                "roles_in_order": list(PAGE_ROLES),
                "scope": "Six-page A4 Claramae structural reference; adapt to A3 dossier without changing garment identity",
            },
            "protocol_authority": {
                "path": "protocol/source/ABC_Protocol_original.pdf",
                "sha256": spec["source_sha256"],
                "sections": [{"id": s["id"], "title_it": s["title_it"],
                              "module": s["module"], "status": "NOT_REVIEWED"}
                             for s in sections],
            },
            "production_stages": [
                {
                    "id": "four_view_couture",
                    "reference_page_role": "four_view_couture",
                    "required_views": list(REQUIRED_VIEWS),
                    "required_outputs": ["artwork/four_view_couture.png", "qc/four_view_source_comparison.json"],
                    "status": "NOT_GENERATED",
                    "tool_stage": "Codex authorized image-generation tool; use style anchor and only this look's photos",
                    "instructions": (
                        "Generate genuine high-quality front, true side, three-quarter and back "
                        "ABC illustrations of the CURRENT garment. Do not repurpose Claramae or "
                        "other garments. Mark unseen construction PROPOSED / TBC. "
                        "Human visual review is required."
                    ),
                },
                {
                    "id": "design_materials_flats",
                    "reference_page_role": "design_materials_flats",
                    "required_outputs": ["technical/front_flat.svg", "technical/back_flat.svg",
                                         "register/materials.json"],
                    "status": "NOT_GENERATED",
                    "instructions": "Draw garment-specific front and back flats and source-grounded fabric/trim register.",
                },
                {
                    "id": "workmanship_detail",
                    "reference_page_role": "workmanship_detail",
                    "required_outputs": ["technical/construction_studies.svg"],
                    "status": "NOT_GENERATED",
                    "instructions": "Draw actual supported stitches, layers and closures; unseen internals remain TBC.",
                },
                {
                    "id": "pattern_assembly",
                    "reference_page_role": "pattern_assembly",
                    "required_outputs": ["patterns/concept_pieces.svg", "technical/assembly_steps.svg"],
                    "status": "NOT_GENERATED",
                    "instructions": "Create garment-specific editable concept pieces. Never claim graded or factory-ready.",
                },
                {
                    "id": "atelier_register",
                    "reference_page_role": "atelier_register",
                    "required_outputs": ["register/specification.json", "register/fabric_trim_colour.json"],
                    "status": "NOT_GENERATED",
                    "instructions": "Every physical measurement, fibre percentage and Pantone remains LAB MUST CONFIRM unless sourced.",
                },
                {
                    "id": "original_photographs",
                    "reference_page_role": "original_photographs",
                    "required_outputs": [x["relative_to_evidence"] for x in photo_records],
                    "status": "SOURCE_BYTES_VERIFIED",
                    "instructions": "Use each supplied original byte-identical photograph; do not replace it with thumbnails.",
                },
            ],
            "dossier_required_output": f"ABC_{garment['look_id']}_Dossier_A3_REVIEW.pdf",
            "owner_approval": False,
            "factory_pattern_ready": False,
            "release_status": "PRODUCTION_BLOCKED_UNTIL_REAL_ARTWORK_AND_TECHNICAL_ASSETS",
            "instructions_for_codex": (
                f"For {garment['look_id']} ({name}), execute ORIGINAL ABC Protocol. "
                "Do not stop after source review. Invoke actually available authorized art tools "
                "for the four distinct views, then create garment-specific technical SVGs, material "
                "registers and A3 layout. Inspect every rendered page against the permanent "
                "six-page structural reference; run all 18 Protocol gates and owner review. "
                "Never present missing visuals as a finished dossier."
            ),
        }
        jobs.append(job)
    target = output_dir / "production_jobs"
    if target.exists() and any(target.iterdir()):
        raise ProductionHandoffError("Production jobs already exist; do not overwrite checkpoints")
    target.mkdir(parents=True, exist_ok=True)
    paths = []
    for job in jobs:
        path = target / f"{job['look_id']}_PRODUCTION_JOB.json"
        path.write_text(json.dumps(job, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        paths.append(path)
    return paths
