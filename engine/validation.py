"""Validation reports for engineering outputs."""

import json
from pathlib import Path

import fitz


def validate_view_consistency(assets: list) -> dict:
    """Check that all four view slots exist and share dimensions when supplied."""
    by_view = {
        getattr(asset, "view", None): asset for asset in assets if getattr(asset, "view", None)
    }
    missing = [
        view for view in ("front", "true_side", "three_quarter", "back") if view not in by_view
    ]
    dimensions = {(a.width, a.height) for a in by_view.values() if a.width and a.height}
    return {
        "complete": not missing,
        "missing_views": missing,
        "consistent_dimensions": len(dimensions) <= 1,
    }


def validate_pdf(path: str | Path) -> dict:
    source = Path(path)
    report = {
        "path": str(source),
        "exists": source.is_file(),
        "valid": False,
        "pages": 0,
        "errors": [],
    }
    if not source.is_file():
        report["errors"].append("PDF does not exist")
        return report
    try:
        document = fitz.open(source)
        report["pages"] = len(document)
        report["valid"] = len(document) > 0
        document.close()
    except Exception as exc:  # pragma: no cover - defensive boundary
        report["errors"].append(str(exc))
    return report


def write_json_report(report: dict, path: str | Path) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return destination
