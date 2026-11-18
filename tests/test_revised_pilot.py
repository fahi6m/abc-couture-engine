import hashlib
import tempfile
import unittest
from pathlib import Path

import fitz

from engine.revised_pilot import build_revised


class RevisedPilotTests(unittest.TestCase):
    def test_revised_layout_and_original_reference_integrity(self):
        root = Path(__file__).parents[1] / "projects/dg-cocktail-evening-2026"
        garment = root / "garments/03_F623MTILME4N0000"
        reference = garment / "reference"
        raw = root / "references/raw"
        for index, name in enumerate(
            (
                "product_front.jpeg",
                "model_front.jpeg",
                "detail_front.jpeg",
                "model_back.jpeg",
                "product_back.jpeg",
                "sequin_closeup.jpeg",
            ),
            33,
        ):
            self.assertEqual(
                hashlib.sha256((reference / name).read_bytes()).hexdigest(),
                hashlib.sha256((raw / f"xref_{index}.jpeg").read_bytes()).hexdigest(),
            )
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "revised.pdf"
            placements = build_revised(garment, output)
            document = fitz.open(output)
            self.assertEqual(len(document), 8)
            self.assertTrue(all(p.rect.width > p.rect.height for p in document))
            self.assertEqual(len(document[0].get_links()), 7)
            self.assertEqual(len(document[4].get_images()), 4)
            self.assertEqual(len(document[7].get_images()), 2)
            self.assertTrue(any(min(p["effective_ppi"]) < 300 for p in placements))
            document.close()
