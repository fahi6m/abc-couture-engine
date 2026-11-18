"""Command-line helpers for creating a safe scaffold dossier and reports."""

import argparse
from pathlib import Path

from .models import Project
from .pdf import build_protocol_demo
from .sample import create_sample_reference
from .validation import validate_pdf, write_json_report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="outputs")
    args = parser.parse_args()
    output_dir = Path(args.output_dir)
    sample = create_sample_reference(output_dir / "SYNTHETIC_SAMPLE_REFERENCE.png")
    pdf = build_protocol_demo(
        Project(project_id="demo", name="ABC Couture Engine"),
        output_dir / "ABC_Couture_Dossier.pdf",
        sample,
    )
    report = validate_pdf(pdf)
    write_json_report(report, output_dir / "VALIDATION_REPORT.json")
    (output_dir / "VALIDATION_REPORT.md").write_text(
        f"# Validation report\n\n- PDF: `{pdf}`\n- Valid: `{report['valid']}`\n- Pages: `{report['pages']}`\n- Protocol source: `PRESERVED`\n- Dossier inputs: `MISSING_LOOK_REFERENCES`\n",
        encoding="utf-8",
    )
    write_json_report(
        {
            "files": [
                str(sample),
                str(pdf),
                str(output_dir / "VALIDATION_REPORT.json"),
                str(output_dir / "VALIDATION_REPORT.md"),
                str(output_dir / "ENGINE_CAPABILITY_REPORT.md"),
            ]
        },
        output_dir / "OUTPUT_MANIFEST.json",
    )
    (output_dir / "ENGINE_CAPABILITY_REPORT.md").write_text(
        "# Engine capability report\n\nCore metadata, asset integrity, evidence tracking, protocol planning, four-plate PDF assembly, and validation are available. The original protocol source is preserved. Account-level Codex image generation is tool-assisted only; no repository provider or API key is used. Manual imports are supported. A real dossier remains blocked until look reference images are supplied.\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
