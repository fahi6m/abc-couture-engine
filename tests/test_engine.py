import json
import tempfile
import unittest
from pathlib import Path

from engine.assets import inspect_image
from engine.models import Evidence, Project
from engine.pdf import build_dossier
from engine.protocol import load_protocol_spec, minimum_pages, validate_dossier_plan
from engine.sample import create_sample_reference
from engine.validation import validate_pdf, validate_view_consistency


class EngineTests(unittest.TestCase):
    def test_protocol_source_has_all_sections_and_page_rule(self):
        spec = load_protocol_spec()
        self.assertEqual(len(spec["sections"]), 18)
        self.assertEqual(minimum_pages(2, spec), 9)
        self.assertEqual(validate_dossier_plan(1, spec["page_types"], spec), [])
        self.assertTrue(validate_dossier_plan(0, [], spec))

    def test_configuration_defaults_and_schema(self):
        root = Path(__file__).parents[1]
        defaults = json.loads((root / "config/defaults.json").read_text())
        self.assertEqual(defaults["protocol_status"], "SOURCE_PRESERVED_LOOK_INPUTS_REQUIRED")
        self.assertFalse(defaults["paid_services_enabled"])
        self.assertFalse(defaults["image_generation_enabled"])
        schema = json.loads((root / "config/schemas/project.schema.json").read_text())
        from jsonschema import Draft202012Validator

        Draft202012Validator.check_schema(schema)

    def test_evidence_labels_are_restricted(self):
        with self.assertRaises(ValueError):
            Evidence("MADE UP", "claim")

    def test_image_integrity_metadata(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reference.png"
            Image.new("RGB", (32, 24), "white").save(path)
            asset = inspect_image(path)
            self.assertEqual((asset.width, asset.height), (32, 24))
            self.assertEqual(len(asset.sha256), 64)

    def test_view_consistency_reports_missing_slots(self):
        self.assertFalse(validate_view_consistency([])["complete"])

    def test_pdf_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            image = create_sample_reference(Path(directory) / "sample.png")
            pdf = build_dossier(Project("demo", "Demo"), Path(directory) / "dossier.pdf", image)
            result = validate_pdf(pdf)
            self.assertTrue(result["valid"])
            self.assertEqual(result["pages"], 3)
            import fitz

            document = fitz.open(pdf)
            self.assertEqual(document[0].rect.width > document[0].rect.height, True)
            self.assertGreaterEqual(len(document[0].get_images()), 1)
            document.close()


if __name__ == "__main__":
    unittest.main()
