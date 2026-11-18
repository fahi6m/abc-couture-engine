"""Source-backed ABC protocol planning and validation."""

import json
from pathlib import Path

ROOT = Path(__file__).parents[1]
SPEC_PATH = ROOT / "protocol" / "protocol_spec.json"


def load_protocol_spec(path: str | Path = SPEC_PATH) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def minimum_pages(look_count: int, spec: dict | None = None) -> int:
    spec = spec or load_protocol_spec()
    return spec["minimum_pages"]["cover"] + look_count * spec["minimum_pages"]["per_look"]


def validate_dossier_plan(
    look_count: int, page_types: list[str], spec: dict | None = None
) -> list[str]:
    spec = spec or load_protocol_spec()
    errors = []
    if look_count < 1:
        errors.append("At least one look is required")
    if "cover" not in page_types:
        errors.append("Visual cover is required")
    missing = [item for item in spec["page_types"] if item not in page_types]
    if missing:
        errors.append("Missing page types: " + ", ".join(missing))
    return errors
