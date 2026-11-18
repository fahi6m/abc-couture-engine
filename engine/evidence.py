"""Evidence tracking and uncertainty-safe project metadata."""

from .models import Evidence, Project


def add_evidence(
    project: Project, statement: str, label: str, source: str | None = None
) -> Evidence:
    item = Evidence(label=label, statement=statement, source=source)
    project.evidence.append(item)
    return item
