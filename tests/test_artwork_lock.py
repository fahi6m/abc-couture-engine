"""The selected four-view sheet must not silently change between PDF builds."""

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from engine.artwork_lock import ArtworkChangedError, verify_all_artwork, verify_locked_artwork
from engine.skirt_single_look import produce


class ArtworkLockTests(unittest.TestCase):
    def test_existing_artwork_fingerprints_match(self):
        verified = verify_all_artwork()
        self.assertEqual(
            set(verified),
            {
                "abc_style_anchor",
                "black_dress_revised",
                "skirt_user_shown_comparison",
                "skirt_review_pdf",
            },
        )

    def test_same_size_pixel_change_is_rejected_before_pdf_generation(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            generated = project / "generated"
            generated.mkdir()
            asset = generated / "four_view_couture.png"
            original = verify_locked_artwork("skirt_review_pdf")
            with Image.open(original) as image:
                altered = image.copy()
            altered.putpixel((0, 0), (20, 40, 60))
            altered.save(asset)
            self.assertEqual(Image.open(asset).size, (1536, 1024))
            with self.assertRaises(ArtworkChangedError):
                produce(project)
            self.assertFalse((project / "output").exists())


if __name__ == "__main__":
    unittest.main()
