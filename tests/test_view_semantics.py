"""Keep photographs, rendered illustrations and technical side views distinct."""
from pathlib import Path

from engine.view_semantics import (
    ALLOWED_VIEWS,
    ViewEvidence,
    assess_four_view_illustration,
    classify_source_views,
)


def test_ap01_side_angle_photo_is_not_orthographic():
    photos = {slot: f"/source/{slot}.png" for slot in ALLOWED_VIEWS}
    classified = classify_source_views(photos)
    assert set(classified) == set(ALLOWED_VIEWS)
    assert classified["true_side"]["projection"] == "side_angle_photo"
    assert classified["true_side"]["kind"] == "source_photo"
    assert classified["true_side"]["geometric_orthographic_verified"] is False
    result = assess_four_view_illustration(classified)
    assert result["status"] == "BLOCKED"
    assert "TRUE_SIDE_IS_NOT_ORTHOGRAPHIC" in result["blockers"]
    assert "NOT_AN_ILLUSTRATION:true_side" in result["blockers"]


def test_missing_view_is_rejected():
    result = assess_four_view_illustration({})
    assert result["status"] == "BLOCKED"
    assert "MISSING_ILLUSTRATION:back" in result["blockers"]


def test_file_without_provenance_cannot_pass(tmp_path):
    fake = tmp_path / "picture.png"
    fake.write_bytes(b"not a real four-view illustration")
    data = {
        slot: ViewEvidence(
            slot=slot,
            kind="generated_illustration",
            projection="orthographic" if slot == "true_side" else "perspective_illustration",
            asset=str(fake),
            verified_against_source=False,
            geometric_orthographic_verified=False,
        ).to_dict()
        for slot in ALLOWED_VIEWS
    }
    result = assess_four_view_illustration(data)
    assert result["status"] == "BLOCKED"
    assert "FIDELITY_NOT_VERIFIED:front" in result["blockers"]


def test_invalid_viewpoint_mapping_rejected():
    try:
        classify_source_views({"front": "front.png"})
    except ValueError:
        pass
    else:
        raise AssertionError("Incomplete source views should be rejected")
