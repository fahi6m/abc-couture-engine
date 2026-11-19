"""Independent ABC source-fidelity release gate (additive, fail closed).

Physical garment fidelity is not inferable from PDF structure or image presence.
No automatic evaluation can override the owner/atelier review or the original
Italian 18-section ABC Protocol. Never self-approve a dossier.
"""
from __future__ import annotations
import hashlib
from pathlib import Path
from collections import Counter
import fitz
from PIL import Image, UnidentifiedImageError

REQUIRED_VIEWS = ("front", "true_side", "three_quarter", "back")


def image_placement_metrics(pdf):
    """Actual embedded raster pixel density; upscaling never adds source detail."""
    with fitz.open(pdf) as doc:
        results = []
        for number, page in enumerate(doc, 1):
            for item in page.get_image_info(xrefs=True):
                bbox = fitz.Rect(item["bbox"])
                if bbox.width <= 0 or bbox.height <= 0:
                    continue
                width, height = item["width"], item["height"]
                results.append({
                    "page": number, "native_px": [width, height],
                    "effective_ppi": round(min(width * 72 / bbox.width,
                                              height * 72 / bbox.height), 1),
                    "aspect_ratio_error_pct": round(
                        100 * abs((bbox.width / bbox.height) / (width / height) - 1), 2),
                })
        return results


def audit_release(pdf_path, *, source_files=(), expected_sha256=None,
                  compliance=None, view_reviews=None, feature_reviews=None,
                  artwork_lock_verified=False, owner_approval=False,
                  min_art_ppi=200):
    """A structural PASS must NOT be interpreted as couture fidelity certification."""
    findings = []
    result = {"release": "NOT APPROVED", "production_ready": False,
              "fidelity_verified": False, "issues": findings}
    pdf = Path(pdf_path)
    if not pdf.is_file():
        findings.append("DOSSIER_PDF_MISSING")
        return result
    expected_sha256 = expected_sha256 or {}
    with fitz.open(pdf) as doc:
        result["pages"] = len(doc)
        if len(doc) < 5:
            findings.append("LESS_THAN_1_COVER_PLUS_4_BOARDS")
        if any(abs(p.rect.width - 1190.55)>3 or abs(p.rect.height - 841.89)>3 for p in doc):
            findings.append("NOT_A3_LANDSCAPE")
    placements = image_placement_metrics(pdf)
    result["image_placement_metrics"] = placements
    if any(x["aspect_ratio_error_pct"] > 3 for x in placements):
        findings.append("PHOTO_ASPECT_RATIO_DISTORTION")
    if any(x["page"] == 2 and x["effective_ppi"] < min_art_ppi for x in placements):
        findings.append("FOUR_VIEW_NATIVE_PRINT_DENSITY_BELOW_TARGET")
    if not placements:
        findings.append("NO_EMBEDDED_PHOTOGRAPHS_OR_ILLUSTRATIONS")
    source_check = []
    for value in source_files:
        p = Path(value)
        if not p.is_file():
            source_check.append({"path": str(p), "status": "MISSING"})
            continue
        try:
            with Image.open(p) as im:
                im.verify()
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
        except (OSError, UnidentifiedImageError):
            source_check.append({"path": str(p), "status": "CORRUPT"})
            continue
        old = expected_sha256.get(p.name)
        source_check.append({"path": str(p), "sha256": digest,
                             "status": "PASS" if not old or old == digest else "HASH_MISMATCH"})
    result["source_checks"] = source_check
    if not source_check or any(x["status"] != "PASS" for x in source_check):
        findings.append("ORIGINAL_SOURCE_FILE_VERIFICATION_INCOMPLETE")
    sections = compliance.get("sections", []) if isinstance(compliance, dict) else []
    result["protocol_counts"] = dict(Counter(x.get("status") for x in sections))
    if len(sections) != 18 or any(x.get("status") != "PASS" for x in sections):
        findings.append("ORIGINAL_18_SECTION_PROTOCOL_NOT_COMPLETE")
    if not artwork_lock_verified:
        findings.append("LOCKED_ARTWORK_STYLE_ANCHOR_NOT_VERIFIED")
    if not isinstance(view_reviews, dict) or any(
        not isinstance(view_reviews.get(v), dict)
        or view_reviews[v].get("reviewed_against_source") is not True
        for v in REQUIRED_VIEWS
    ):
        findings.append("FOUR_VIEW_SOURCE_COMPARISON_NOT_SIGNED_OFF")
    if not isinstance(feature_reviews, list) or not feature_reviews or any(
        row.get("result") != "MATCHED_AND_REVIEWED"
        for row in feature_reviews
    ):
        findings.append("GARMENT_DETAILS_MOTIF_CUP_BRIDGE_TRIM_UNVERIFIED")
    if not owner_approval:
        findings.append("OWNER_ABC_FINAL_APPROVAL_NOT_RECEIVED")
    return result


def main(argv=None):
    """CLI for Codex cloud tasks. Write real review JSON; block false release."""
    import argparse
    import json
    parser=argparse.ArgumentParser(description="ABC source-fidelity review gate (not an automatic approval)")
    parser.add_argument("pdf",type=Path)
    parser.add_argument("--source-file",type=Path,action="append",default=[])
    parser.add_argument("--compliance",type=Path)
    parser.add_argument("--view-reviews",type=Path)
    parser.add_argument("--feature-reviews",type=Path)
    parser.add_argument("--artwork-lock-verified",action="store_true")
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args(argv)
    def read_if(path,default=None):
        return json.loads(path.read_text(encoding="utf-8")) if path else default
    report=audit_release(
        args.pdf,source_files=args.source_file,
        compliance=read_if(args.compliance),
        view_reviews=read_if(args.view_reviews),
        feature_reviews=read_if(args.feature_reviews),
        artwork_lock_verified=args.artwork_lock_verified,
        owner_approval=False,
    )
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\\n",encoding="utf-8")
    print(json.dumps({"release":report["release"],"production_ready":report["production_ready"],
                      "issues":report["issues"],"report":str(args.output)},ensure_ascii=False,indent=2))
    return 0 if not report["issues"] else 2


if __name__=="__main__":
    raise SystemExit(main())
