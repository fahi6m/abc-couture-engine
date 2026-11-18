"""Regression tests for experimental fail-closed dossier gate."""
import tempfile
import unittest
from pathlib import Path

import fitz

from engine.quality_gate_experimental import audit_dossier


class QualityGateTests(unittest.TestCase):
    def test_missing_pdf_fails(self):
        result = audit_dossier("/definitely/missing.pdf", look_count=1)
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("PDF_MISSING", result["issues"])

    def test_empty_a3_pdf_fails_even_when_parseable(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "empty.pdf"
            doc = fitz.open()
            doc.new_page(width=1190.55, height=841.89)
            doc.save(path)
            doc.close()
            result = audit_dossier(path, look_count=1)
            self.assertEqual(result["status"], "FAIL")
            self.assertIn("PAGE_1_NEAR_BLANK_RENDER", result["issues"])
            self.assertIn("PAGE_MANIFEST_MISSING_OR_WRONG_LENGTH", result["issues"])

    def test_non_a3_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "letter.pdf"
            doc = fitz.open()
            page = doc.new_page(width=792, height=612)
            page.insert_text((72, 72), "Test")
            doc.save(path)
            doc.close()
            result = audit_dossier(path, look_count=1)
            self.assertIn("PAGE_1_NOT_A3", result["issues"])

    def test_human_flag_does_not_auto_approve(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "page.pdf"
            doc = fitz.open()
            page = doc.new_page(width=1190.55, height=841.89)
            page.insert_text((72, 72), "Test")
            doc.save(path)
            doc.close()
            result = audit_dossier(path, look_count=1, human_visual_review=True)
            self.assertNotEqual(result["status"], "PASS")
            self.assertEqual(result["visual_fidelity"], "NOT_VERIFIED")


if __name__ == "__main__":
    unittest.main()
