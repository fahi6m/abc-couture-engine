"""Core serializable models; protocol claims remain source-backed only."""

from dataclasses import asdict, dataclass, field
from typing import Any

EVIDENCE_LABELS = (
    "OBSERVED",
    "INFERRED / TBC",
    "PROPOSED / TBC",
    "UNSEEN / TBC",
    "LAB MUST CONFIRM",
)
VIEW_SLOTS = ("front", "true_side", "three_quarter", "back")


@dataclass
class Evidence:
    label: str
    statement: str
    source: str | None = None

    def __post_init__(self) -> None:
        if self.label not in EVIDENCE_LABELS:
            raise ValueError(f"Unknown evidence label: {self.label}")


@dataclass
class Asset:
    asset_id: str
    kind: str
    path: str
    view: str | None = None
    sha256: str | None = None
    width: int | None = None
    height: int | None = None
    provenance: dict[str, Any] = field(default_factory=dict)


@dataclass
class Project:
    project_id: str
    name: str
    evidence: list[Evidence] = field(default_factory=list)
    assets: list[Asset] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
