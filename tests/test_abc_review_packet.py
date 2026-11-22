"""Review packet checks preserve evidence and never turn a render into approval."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import fitz
from PIL import Image

from engine import abc_review_packet as packet


def _file(path, data):
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def _inputs(tmp_path):
    protocol = tmp_path / "protocol.pdf"
    reference = tmp_path / "claramae.pdf"
    parts = [tmp_path / "part1.pdf", tmp_path / "part2.pdf"]
    dossier = tmp_path / "dioni.pdf"
    for path, pages in [(protocol, 12), (reference, 6), (parts[0], 28),
                        (parts[1], 25), (dossier, 8)]:
        doc = fitz.open()
        for i in range(pages):
            page = doc.new_page(width=1190.55, height=841.89)
            page.insert_text((40, 40), f"Page {i + 1}")
        doc.save(path)
        doc.close()
    source = tmp_path / "source"
    source.mkdir()
    Image.new("RGB", (160, 200), "#125574").save(source / "front.png")
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"source_sha256": packet.digest(protocol),
                                "sections": [{"id": i, "title_it": f"Section {i}"}
                                             for i in range(1, 19)]}))
    return {"dossier": dossier, "reference": reference, "protocol": protocol,
            "corpus": tuple(parts), "protocol_spec": spec, "source_dir": source,
            "output": tmp_path / "review"}


class ReviewPacketTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.args = _inputs(Path(self.temp.name))
        protocol, reference, corpus = (self.args[k] for k in ("protocol", "reference", "corpus"))
        for name, value in [("PROTOCOL_SHA", packet.digest(protocol)),
                            ("CLARAMAE_SHA", packet.digest(reference)),
                            ("CORPUS_SHAS", tuple(packet.digest(p) for p in corpus))]:
            context = patch.object(packet, name, value)
            context.start()
            self.addCleanup(context.stop)

    def test_page_pairing_and_no_automatic_approval(self):
        args = self.args
        original = packet.digest(args["source_dir"] / "front.png")
        result = packet.build_review_packet(**args)
        self.assertEqual(result["comparisons"], 8)
        report = json.loads((args["output"] / "review_report.json").read_text())
        self.assertEqual([p["reference_page"] for p in report["page_comparisons"]],
                         [None, 1, 2, 3, 4, 5, 6, 6])
        self.assertEqual(len(report["protocol_18_sections"]), 18)
        self.assertTrue(all(p["status"] == "PENDING_EVIDENCE_REVIEW"
                            for p in report["protocol_18_sections"]))
        self.assertFalse(report["factory_ready"])
        self.assertEqual(report["source_images"][0]["sha256"], original)
        self.assertEqual(packet.digest(args["source_dir"] / "front.png"), original)
        with Image.open(args["output"] / "page_comparisons/page_05_comparison.png") as im:
            self.assertEqual(im.size, (2200, 910))

    def test_changed_reference_fails_before_creating_output(self):
        args = self.args
        args["reference"].write_bytes(args["reference"].read_bytes() + b"changed")
        with self.assertRaisesRegex(packet.ReviewInputError, "Claramae reference"):
            packet.build_review_packet(**args)
        self.assertFalse(args["output"].exists())

    def test_refuses_overwrite_and_output_inside_source(self):
        args = self.args
        args["output"].mkdir()
        (args["output"] / "keep.txt").write_text("preserve")
        with self.assertRaises(FileExistsError):
            packet.build_review_packet(**args)
        self.assertEqual((args["output"] / "keep.txt").read_text(), "preserve")
        args["output"] = args["source_dir"] / "inside"
        with self.assertRaisesRegex(packet.ReviewInputError, "separate"):
            packet.build_review_packet(**args)


if __name__ == "__main__":
    unittest.main()
