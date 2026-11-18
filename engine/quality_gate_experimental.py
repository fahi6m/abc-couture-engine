"""Fail-closed, evidence-aware PDF quality gate for experimental ABC dossiers.

This is a structural preflight, not automated certification of garment fidelity.
No existing engine modules or permanent instructions are modified.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import fitz

REQUIRED_VIEWS = ("front", "true_side", "three_quarter", "back")
REQUIRED_PAGES = ("cover", "fashion_illustration", "technical_drawing",
                  "construction_details", "original_references")
EVIDENCE_STATES = ("OBSERVED", "INFERRED / TBC", "PROPOSED / TBC",
                   "UNSEEN / TBC", "LAB MUST CONFIRM")


def audit_dossier(pdf_path, *, look_count, page_manifest=None, view_manifest=None,
                  human_visual_review=False):
    """Return structured PASS/PARTIAL/FAIL; missing evidence never silently passes.

    page_manifest: one entry per PDF page, with 'type' and optional 'look_id'.
    view_manifest: per-look mapping of view -> {source, evidence_state, sha256}.
    """
    path = Path(pdf_path)
    issues = []
    result = {"status": "FAIL", "pdf": str(path), "pages": 0,
              "issues": issues, "visual_fidelity": "NOT_VERIFIED",
              "protocol_completeness": "NOT_VERIFIED"}
    if not isinstance(look_count, int) or look_count < 1:
        issues.append("INVALID_LOOK_COUNT")
    if not path.is_file():
        issues.append("PDF_MISSING")
        return result
    try:
        with fitz.open(path) as doc:
            result["pages"] = len(doc)
            if not doc or doc.is_encrypted:
                issues.append("EMPTY_OR_ENCRYPTED_PDF")
                return result
            for i, page in enumerate(doc):
                rect = page.rect
                if rect.width <= rect.height:
                    issues.append(f"PAGE_{i+1}_NOT_LANDSCAPE")
                # ISO A3 landscape: 420 x 297 mm = approx 1190.55 x 841.89 pt.
                if abs(rect.width - 1190.55) > 3 or abs(rect.height - 841.89) > 3:
                    issues.append(f"PAGE_{i+1}_NOT_A3")
                if not page.get_text().strip() and not page.get_images(full=True) and not page.get_drawings():
                    issues.append(f"PAGE_{i+1}_EMPTY_CONTENT")
                try:
                    pix = page.get_pixmap(matrix=fitz.Matrix(0.3, 0.3), alpha=False)
                    data = pix.samples
                    if data and sum(b < 245 for b in data) / len(data) < 0.001:
                        issues.append(f"PAGE_{i+1}_NEAR_BLANK_RENDER")
                except Exception as exc:
                    issues.append(f"PAGE_{i+1}_RENDER_ERROR:{type(exc).__name__}")
    except Exception as exc:
        issues.append(f"PDF_OPEN_ERROR:{type(exc).__name__}")
        return result

    if not isinstance(page_manifest, list) or len(page_manifest) != result["pages"]:
        issues.append("PAGE_MANIFEST_MISSING_OR_WRONG_LENGTH")
    else:
        kinds = [entry.get("type") for entry in page_manifest if isinstance(entry, dict)]
        for kind in REQUIRED_PAGES:
            if kind not in kinds:
                issues.append(f"REQUIRED_PAGE_MISSING:{kind}")
        if kinds and kinds[0] != "cover":
            issues.append("COVER_NOT_FIRST")
        for kind in REQUIRED_PAGES[1:]:
            count = sum(1 for k in kinds if k == kind)
            if count < look_count:
                issues.append(f"INSUFFICIENT_{kind.upper()}_PAGES")

    if not isinstance(view_manifest, dict) or len(view_manifest) < look_count:
        issues.append("VIEW_MANIFEST_MISSING")
    else:
        for look_id, views in view_manifest.items():
            for view in REQUIRED_VIEWS:
                record = views.get(view) if isinstance(views, dict) else None
                if not isinstance(record, dict) or not record.get("source"):
                    issues.append(f"VIEW_MISSING:{look_id}:{view}")
                    continue
                if record.get("evidence_state") not in EVIDENCE_STATES:
                    issues.append(f"EVIDENCE_STATE_MISSING:{look_id}:{view}")
                asset = Path(record["source"])
                if not asset.is_file():
                    issues.append(f"VIEW_ASSET_MISSING:{look_id}:{view}")
                elif record.get("sha256") != hashlib.sha256(asset.read_bytes()).hexdigest():
                    issues.append(f"VIEW_CHECKSUM_MISMATCH:{look_id}:{view}")

    result["protocol_completeness"] = "STRUCTURAL_PASS" if not issues else "FAIL"
    # Human review flag is not proof: external approval is deliberately never automatic.
    result["human_review_supplied"] = bool(human_visual_review)
    result["status"] = "PARTIAL" if not issues else "FAIL"
    return result


def write_audit(result, destination):
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path
