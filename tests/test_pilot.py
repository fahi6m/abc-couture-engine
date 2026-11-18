import tempfile
import unittest
from pathlib import Path

import fitz

from engine.pilot import build_pilot_dossier


class PilotTests(unittest.TestCase):
    def test_real_reference_pilot_has_five_landscape_pages(self):
        repository = Path(__file__).parents[1]
        garment = (
            repository
            / "projects"
            / "dg-cocktail-evening-2026"
            / "garments"
            / "03_F623MTILME4N0000"
        )
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "pilot.pdf"
            build_pilot_dossier(garment, output)
            document = fitz.open(output)
            self.assertEqual(len(document), 5)
            self.assertTrue(all(page.rect.width > page.rect.height for page in document))
            self.assertGreaterEqual(sum(len(page.get_images()) for page in document), 13)
            document.close()


if __name__ == "__main__":
    unittest.main()
