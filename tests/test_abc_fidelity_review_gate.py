"""Source fidelity is NOT certified by PDF structure, thumbnails or unit tests."""
from pathlib import Path

import fitz
from PIL import Image

from engine.abc_fidelity_review_gate import audit_release, image_placement_metrics


def make_pdf(tmp_path, size=(1536,1024), stretch=False):
    picture=tmp_path/"drawing.png"
    Image.new("RGB",size,(248,245,242)).save(picture)
    path=tmp_path/"test.pdf"
    doc=fitz.open()
    for i in range(5):
        page=doc.new_page(width=1190.55,height=841.89)
        page.insert_text((50,55),"ABC REVIEW / NOT APPROVED",fontsize=15)
        if i==1:
            r=fitz.Rect(70,105,1120,805)
            page.insert_image(r,filename=str(picture),keep_proportion=not stretch)
    doc.save(path)
    return path,picture


def test_missing_pdf_blocks(tmp_path):
    r=audit_release(tmp_path/"not-found.pdf")
    assert "DOSSIER_PDF_MISSING" in r["issues"]
    assert not r["production_ready"]
    assert r["release"]=="NOT APPROVED"


def test_structural_pdf_never_certifies_couture(tmp_path):
    pdf,pic=make_pdf(tmp_path)
    compliance={"sections":[{"section":i,"status":"PASS"} for i in range(1,19)]}
    review={v:{"reviewed_against_source":True}
            for v in ("front","true_side","three_quarter","back")}
    r=audit_release(pdf,source_files=[pic],compliance=compliance,
                    view_reviews=review,
                    feature_reviews=[{"result":"MATCHED_AND_REVIEWED"}],
                    artwork_lock_verified=True,owner_approval=True)
    assert "FOUR_VIEW_NATIVE_PRINT_DENSITY_BELOW_TARGET" in r["issues"]
    assert not r["production_ready"]
    assert r["release"]=="NOT APPROVED"


def test_four_view_low_native_ppi_is_real(tmp_path):
    pdf,_=make_pdf(tmp_path,size=(1536,1024))
    ppi=image_placement_metrics(pdf)
    assert len(ppi)==1
    assert ppi[0]["page"]==2
    assert ppi[0]["effective_ppi"]<200


def test_distorted_picture_fails(tmp_path):
    pdf,pic=make_pdf(tmp_path,size=(700,700),stretch=True)
    r=audit_release(pdf,source_files=[pic])
    assert "PHOTO_ASPECT_RATIO_DISTORTION" in r["issues"]


def test_no_reference_or_human_reviews_fails(tmp_path):
    pdf,_=make_pdf(tmp_path)
    r=audit_release(pdf)
    assert "ORIGINAL_SOURCE_FILE_VERIFICATION_INCOMPLETE" in r["issues"]
    assert "FOUR_VIEW_SOURCE_COMPARISON_NOT_SIGNED_OFF" in r["issues"]
    assert "GARMENT_DETAILS_MOTIF_CUP_BRIDGE_TRIM_UNVERIFIED" in r["issues"]
    assert "OWNER_ABC_FINAL_APPROVAL_NOT_RECEIVED" in r["issues"]
