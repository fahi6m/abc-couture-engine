"""Integration for user-facing ABC START with actual original byte preservation."""
from __future__ import annotations

import hashlib
import io
import json
import zipfile
from pathlib import Path
import fitz
import pytest
from PIL import Image
from engine.abc_start import run, InputError, find_source

ROOT=Path(__file__).resolve().parents[1]


def test_pdf_start_fixed_reference_and_separate_dossiers(tmp_path):
    source=ROOT/"references/fixed/ABC_ARCHIVE_INPUT_5PAGE_REFERENCE.pdf"
    result=run(source,tmp_path/"pdf-run")
    assert result["status"]=="SOURCE_REVIEW_CREATED_NOT_FINAL"
    assert result["look_count"]==5
    assert result["photo_count"]>=20
    assert len(list((tmp_path/"pdf-run").glob("ABC-SRC-*_REVIEW_NOT_APPROVED.pdf")))==5
    with fitz.open(result["combined_pdf"]) as doc:
        assert len(doc)==21
    with zipfile.ZipFile(result["zip"]) as z:
        assert z.testzip() is None
        assert len([name for name in z.namelist()
                    if name.startswith("ABC-SRC-") and name.endswith("_REVIEW_NOT_APPROVED.pdf")]) == 5


def test_image_folder_and_one_pptx_slide(tmp_path):
    image_dir=tmp_path/"my_ref"
    image_dir.mkdir()
    for i in range(3):
        im=Image.new("RGB",(110+i*20,140+i*10),(10+i*20, 30, 80))
        im.save(image_dir/f"photo{i}.png")
    run_dir=tmp_path/"image-run"
    result=run(image_dir,run_dir)
    assert result["look_count"]==1
    assert result["photo_count"]==3
    assert result["final_release"]=="BLOCKED / NOT APPROVED"
    with fitz.open(result["combined_pdf"]) as doc:
        assert len(doc)==5
        assert sum(len(p.get_images()) for p in doc)>=3
    manifest=json.loads((run_dir/"evidence/SOURCE_EVIDENCE_MANIFEST.json").read_text())
    for photo in manifest["products"][0]["original_images"]:
        extracted=run_dir/"evidence"/photo["relative_path"]
        assert hashlib.sha256(extracted.read_bytes()).hexdigest()==photo["sha256"]

    # Real OOXML PowerPoint with two pictures on slide 1 and one on slide 2.
    from pptx import Presentation
    prs=Presentation()
    for photos in [[0,1],[2]]:
        slide=prs.slides.add_slide(prs.slide_layouts[6])
        for k in photos:
            from pptx.util import Inches
            slide.shapes.add_picture(str(image_dir/f"photo{k}.png"), Inches(k+1), Inches(1), height=Inches(3))
    deck=tmp_path/"original_deck.pptx"
    prs.save(deck)
    r=run(deck,tmp_path/"pptx-run")
    assert r["look_count"]==2
    assert r["photo_count"]==3
    r2=run(deck,tmp_path/"pptx-selected",selection_id=None)
    assert r2["look_count"]==2


def test_existing_canva_selections_block_without_actual_images(tmp_path,monkeypatch):
    monkeypatch.delenv("ABC_INPUT_PATH",raising=False)
    for key in ("CANVA-DAG3UN1vDCU-P0007","CANVA-DAG3sTYCwx4-P0005"):
        r=run(None,tmp_path/"no-src",selection_id=key,input_dir=tmp_path/"empty")
        assert r["status"]=="BLOCKED_CANVA_SOURCE_BYTES"
        assert r["source_assets_known"] in (5,3)


def test_refuses_overwrite_and_unsupported_input(tmp_path):
    src=tmp_path/"photo.jpg"
    Image.new("RGB",(90,160)).save(src)
    dest=tmp_path/"keep"
    dest.mkdir()
    (dest/"old.txt").write_text("keep")
    with pytest.raises(FileExistsError):
        run(src,dest)
    assert (dest/"old.txt").read_text()=="keep"
    bad=tmp_path/"data.txt"
    bad.write_text("wrong input")
    with pytest.raises(InputError):
        run(bad,tmp_path/"bad-output")


def test_exact_source_hash_pin_blocks_substitution(tmp_path):
    source = ROOT / "references/fixed/ABC_ARCHIVE_INPUT_5PAGE_REFERENCE.pdf"
    actual = hashlib.sha256(source.read_bytes()).hexdigest()
    result = run(source, tmp_path / "pinned", expected_source_sha256=actual)
    assert result["status"] == "SOURCE_REVIEW_CREATED_NOT_FINAL"
    with pytest.raises(InputError, match="SHA-256 mismatch"):
        run(source, tmp_path / "wrong", expected_source_sha256="0" * 64)


def test_invalid_exact_source_hash_is_rejected(tmp_path):
    source = ROOT / "references/fixed/ABC_ARCHIVE_INPUT_5PAGE_REFERENCE.pdf"
    with pytest.raises(InputError, match="exactly 64 hexadecimal"):
        run(source, tmp_path / "bad-hash", expected_source_sha256="not-a-hash")
