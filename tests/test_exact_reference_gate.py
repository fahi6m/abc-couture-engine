import shutil

import pytest

from engine.exact_reference_gate import ExactReferenceError, verify_exact_reference


def test_exact_reference_copy_passes(tmp_path):
    reference = tmp_path / "reference.pdf"
    output = tmp_path / "output.pdf"
    shutil.copyfile("references/approved/ABC_AP01_Claramae_Original_6_Page_A4_Reference.pdf", reference)
    shutil.copyfile(reference, output)
    report = verify_exact_reference(reference, output)
    assert report["status"] == "EXACT_REFERENCE_MATCH"


def test_changed_output_fails(tmp_path):
    reference = tmp_path / "reference.pdf"
    output = tmp_path / "output.pdf"
    shutil.copyfile("references/approved/ABC_AP01_Claramae_Original_6_Page_A4_Reference.pdf", reference)
    output.write_bytes(reference.read_bytes() + b"changed")
    with pytest.raises(ExactReferenceError, match="EXACT_MATCH_FAILED"):
        verify_exact_reference(reference, output)
