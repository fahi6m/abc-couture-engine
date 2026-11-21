"""Checks the exact owner-supplied six-page layout authority."""
import tempfile
import unittest
from pathlib import Path

from engine.abc_structural_reference import StructuralReferenceError, validate


class StructuralReferenceTests(unittest.TestCase):
    def test_exact_six_page_reference(self):
        report = validate()
        self.assertEqual(report["status"], "EXACT_SIX_PAGE_REFERENCE_VERIFIED")
        self.assertEqual([page["role"] for page in report["pages"]], [
            "four_view_couture", "design_materials_flats", "workmanship_detail",
            "pattern_assembly", "atelier_register", "original_photographs"])

    def test_corrupt_reference_blocks(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "references/approved/ABC_AP01_Claramae_Original_6_Page_A4_Reference.pdf"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"not the reference")
            with self.assertRaises(StructuralReferenceError):
                validate(Path(folder))


if __name__ == "__main__":
    unittest.main()
