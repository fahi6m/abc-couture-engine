"""Guard against approving a review PDF when original slide bytes are absent."""

import tempfile
import unittest
from pathlib import Path

import fitz

from engine.skirt_single_look import produce


class SkirtSingleLookTests(unittest.TestCase):
    def test_review_artifact_discloses_missing_source_and_low_ppi(self):
        source = (
            Path(__file__).parents[1]
            / "projects/dg-skirt-F4DE8ZGDD0VS8400/generated/four_view_couture.png"
        )
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "generated").mkdir()
            (project / "generated/four_view_couture.png").write_bytes(source.read_bytes())
            audit = produce(project)
            with fitz.open(audit["pdf"]) as document:
                self.assertEqual(len(document), 6)
                self.assertTrue(all(page.rect.width > page.rect.height for page in document))
                self.assertIn("ORIGINAL SLIDE IMAGE BYTES NOT AVAILABLE", document[0].get_text())
                self.assertEqual(sum(len(page.get_images()) for page in document), 1)
            self.assertEqual(audit["production_status"], "NOT APPROVED")
            self.assertFalse(audit["raster_ppi_target_met"])
            self.assertEqual(audit["original_reference_images_embedded"], 0)
            self.assertEqual(audit["page_text_outside_media_box"], 0)


if __name__ == "__main__":
    unittest.main()
