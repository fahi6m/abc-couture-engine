"""Regression checks for the additive universal ABC one-line entry.

Tests do not modify any protocol, prompt, reference image, or locked artwork.
"""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
ORIGINAL_SHA="ecfa09248b1a90356d8e48c1c1e93df8cfd6ea2bff700806e98663c4af28d9f4"


def test_authoritative_pdf_preserved():
    pdf=ROOT/"protocol/source/ABC_Protocol_original.pdf"
    assert pdf.is_file()
    assert hashlib.sha256(pdf.read_bytes()).hexdigest()==ORIGINAL_SHA


def test_all_18_sections_unchanged_and_views_retained():
    spec=json.loads((ROOT/"protocol/protocol_spec.json").read_text(encoding="utf8"))
    assert spec["protocol_id"]=="ABC"
    assert spec["source_sha256"]==ORIGINAL_SHA
    assert len(spec["sections"])==18
    assert [s["id"] for s in spec["sections"]]==list(range(1,19))
    assert spec["required_view_slots"]==["front","true_side","three_quarter","back"]
    assert spec["minimum_pages"]=={"cover":1,"per_look":4}


def test_universal_entry_additive_and_category_neutral():
    original=(ROOT/".agents/skills/abc-couture/SKILL.md").read_text(encoding="utf8")
    wrapper=(ROOT/".agents/skills/abc-universal-start/SKILL.md").read_text(encoding="utf8")
    guide=(ROOT/"docs/ABC_START_HERE_BN.md").read_text(encoding="utf8")
    assert original.startswith("---\nname: abc-couture\n")
    assert wrapper.startswith("---\nname: abc-universal-start\n")
    for keyword in ("lingerie","dresses","shirts","tops","skirts","corsets","swimwear"):
        assert keyword in wrapper.lower()
    for keyword in ("FRONT","TRUE SIDE","THREE-QUARTER","BACK","18", "ABC-FINAL"):
        assert keyword in wrapper
    assert "ABC START:" in guide
    assert "প্রয়োজন নেই" in guide
    assert (ROOT/"AGENTS.md").is_file()
    assert (ROOT/"config/artwork_locks.json").is_file()
