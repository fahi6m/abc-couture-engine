"""Fail-closed verifier for a genuinely exact reference reproduction.

An output can be called 100% identical only when its bytes match the supplied
reference. Similar layout or page structure is review evidence, not identity.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import fitz


class ExactReferenceError(ValueError):
    """The proposed output is not an exact reproduction of the reference."""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_exact_reference(reference: str | Path, output: str | Path) -> dict:
    """Verify byte identity and basic PDF readability."""
    reference_path = Path(reference).expanduser().resolve()
    output_path = Path(output).expanduser().resolve()
    if not reference_path.is_file():
        raise ExactReferenceError(f"Reference file is missing: {reference_path}")
    if not output_path.is_file():
        raise ExactReferenceError(f"Output file is missing: {output_path}")
    reference_sha = sha256(reference_path)
    output_sha = sha256(output_path)
    if reference_sha != output_sha:
        raise ExactReferenceError(
            "EXACT_MATCH_FAILED: output SHA-256 differs from the supplied reference"
        )
    try:
        with fitz.open(reference_path) as reference_pdf, fitz.open(output_path) as output_pdf:
            if len(reference_pdf) != len(output_pdf):
                raise ExactReferenceError("EXACT_MATCH_FAILED: PDF page count differs")
            for number, (reference_page, output_page) in enumerate(
                zip(reference_pdf, output_pdf), 1
            ):
                if reference_page.rect != output_page.rect:
                    raise ExactReferenceError(
                        f"EXACT_MATCH_FAILED: page {number} dimensions differ"
                    )
    except ExactReferenceError:
        raise
    except Exception as exc:
        raise ExactReferenceError(f"EXACT_MATCH_FAILED: unreadable PDF: {exc}") from exc
    return {"status": "EXACT_REFERENCE_MATCH", "reference": str(reference_path),
            "output": str(output_path), "sha256": reference_sha}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify byte-identical reference reproduction")
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    try:
        report = verify_exact_reference(args.reference, args.output)
    except ExactReferenceError as exc:
        report = {"status": "EXACT_REFERENCE_MATCH_FAILED", "error": str(exc)}
        if args.report:
            args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 2
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
