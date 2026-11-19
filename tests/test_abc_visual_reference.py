"""Contract regression for permanent 53-page Agent Provocateur ABC visual reference."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import fitz
import pytest

from engine.abc_visual_reference import ROOT, CONTRACT, VisualReferenceError, validate_corpus, assemble_corpus

def test_permanent_53_pages_ten_looks_reference():
    result=validate_corpus(ROOT)
    assert result["status"]=="REFERENCE_CORPUS_VALIDATED_NOT_DOSSIER_APPROVED"
    assert result["pages"]==53
    assert result["looks"]==10
    assert result["partial_looks"]==[
        "ABC-AP-02","ABC-AP-04","ABC-AP-06","ABC-AP-07",
        "ABC-AP-08","ABC-AP-09","ABC-AP-10"
    ]
    assert result["exemplar_looks"]==["ABC-AP-01","ABC-AP-03","ABC-AP-05"]
    assert len(result["parts"])==2
    assert sum(part["pages"] for part in result["parts"])==53

def test_six_page_claramae_exemplar_is_not_current_garment():
    cfg=json.loads((ROOT/CONTRACT).read_text(encoding="utf-8"))
    assert cfg["user_supplied_six_page_pdf"]["pages"]==6
    assert cfg["user_supplied_six_page_pdf"]["format"]=="A4 landscape"
    assert cfg["looks"][0]["pages"]==[1,6]
    roles=[x["role"] for x in cfg["six_page_exemplar_layout"]]
    assert roles==[
        "four_view_couture","design_materials_flats","workmanship_detail",
        "pattern_assembly","atelier_register","original_photographs"
    ]
    assert "newly attached" in cfg["authorities"]["content"]
    assert "NOT" in cfg["user_supplied_six_page_pdf"]["repository_equivalent_visual_content"]
    with fitz.open(ROOT/cfg["full_corpus"]["parts"][0]["path"]) as pdf:
        # The actual first Claramae 6 pages are present, not just a documented example.
        assert all("ABC-AP-01" in pdf[i].get_text() for i in range(6))
        assert pdf[0].get_images(full=True)
        assert "ORIGINAL PHOTOGRAPHS" in pdf[5].get_text()
        assert len(pdf[5].get_images(full=True))>=5

def test_sha_pins_match_all_real_pdf_bytes():
    cfg=json.loads((ROOT/CONTRACT).read_text(encoding="utf-8"))
    for part in cfg["full_corpus"]["parts"]:
        actual=(ROOT/part["path"]).read_bytes()
        assert hashlib.sha256(actual).hexdigest()==part["sha256"]

def test_reference_gates_fail_closed_for_missing_repo(tmp_path):
    empty=tmp_path/"moved-repo"
    empty.mkdir()
    with pytest.raises(VisualReferenceError,match="CONTRACT_MISSING"):
        validate_corpus(empty)

def test_reference_is_not_a_final_dossier():
    result=validate_corpus(ROOT)
    assert result["status"].endswith("NOT_DOSSIER_APPROVED")
    assert "NOT automatically verified" in result["limitations"]

def test_on_demand_single_53_page_a3_reference_without_source_rewrite(tmp_path):
    destination=tmp_path/"ABC_AP_10_PRODUCTS_FULL_REFERENCE_A3.pdf"
    original=validate_corpus(ROOT)
    combined=assemble_corpus(destination,ROOT)
    assert combined["status"]=="COMBINED_REFERENCE_CREATED_NOT_DOSSIER"
    assert combined["pages"]==53
    assert combined["original_parts_unchanged"] is True
    assert combined["sha256"]==hashlib.sha256(destination.read_bytes()).hexdigest()
    with fitz.open(destination) as doc:
        assert len(doc)==53
        assert "ABC-AP-01" in doc[0].get_text()
        assert "ABC-AP-10" in doc[-1].get_text()
        assert all(abs(p.rect.width-1190.55)<3 and abs(p.rect.height-841.89)<3 for p in doc)
    assert original["parts"]==validate_corpus(ROOT)["parts"]
    with pytest.raises(VisualReferenceError,match="OVERWRITE"):
        assemble_corpus(destination,ROOT)
