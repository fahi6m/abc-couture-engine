"""Source-view semantics and fail-closed illustration evidence for ABC Couture.

A side-angle *photograph* is never an orthographic technical side drawing.
Source-photo availability and illustration completeness are separate checks.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Mapping

ALLOWED_VIEWS = ("front", "true_side", "three_quarter", "back")
ALLOWED_KIND = ("source_photo", "generated_illustration", "technical_flat")
ALLOWED_PROJECTION = ("frontal_photo", "side_angle_photo", "three_quarter_photo",
                      "rear_photo", "orthographic", "perspective_illustration", "unknown")


@dataclass(frozen=True)
class ViewEvidence:
    slot: str
    kind: str
    projection: str
    asset: str
    verified_against_source: bool = False
    geometric_orthographic_verified: bool = False

    def to_dict(self):
        return asdict(self)


def classify_source_views(source_mapping: Mapping[str, str]) -> dict:
    """Classify observed photos accurately; don't promote them to illustration proofs."""
    photo_projection = {
        "front": "frontal_photo",
        "true_side": "side_angle_photo",
        "three_quarter": "three_quarter_photo",
        "back": "rear_photo",
    }
    if set(source_mapping) != set(ALLOWED_VIEWS):
        raise ValueError("Four source viewpoint slots are required for this AP-01 mapping")
    return {
        slot: ViewEvidence(slot, "source_photo", photo_projection[slot],
                           str(source_mapping[slot])).to_dict()
        for slot in ALLOWED_VIEWS
    }


def assess_four_view_illustration(evidence: Mapping[str, Mapping]) -> dict:
    """Report missing or unverifiable illustration slots. Never approve a photo alone."""
    blockers = []
    for slot in ALLOWED_VIEWS:
        record = evidence.get(slot)
        if not isinstance(record, Mapping):
            blockers.append(f"MISSING_ILLUSTRATION:{slot}")
            continue
        if record.get("slot") != slot:
            blockers.append(f"WRONG_VIEW_SLOT:{slot}")
        kind = record.get("kind")
        if kind != "generated_illustration":
            blockers.append(f"NOT_AN_ILLUSTRATION:{slot}")
        if not record.get("verified_against_source", False):
            blockers.append(f"FIDELITY_NOT_VERIFIED:{slot}")
        if slot == "true_side" and not record.get("geometric_orthographic_verified", False):
            blockers.append("TRUE_SIDE_PROJECTION_NOT_VERIFIED")
        if slot == "true_side" and record.get("projection") != "orthographic":
            blockers.append("TRUE_SIDE_IS_NOT_ORTHOGRAPHIC")
        asset = record.get("asset", "")
        if not asset or not Path(asset).is_file():
            blockers.append(f"ILLUSTRATION_ASSET_MISSING:{slot}")
    return {
        "status": "BLOCKED" if blockers else "STRUCTURAL_EVIDENCE_COMPLETE",
        "independent_couture_approval": False,
        "blockers": blockers,
    }
