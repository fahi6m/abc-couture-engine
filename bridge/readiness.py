"""Evidence-based ABC engine readiness report for a fresh Codex cloud task.

This is an audit, not a dossier generator. Reports genuine limitations as
BLOCKED and never upgrades any user's review status to APPROVED.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

from .queue import read_json, selection_id
from .natural_language import parse_requests, resolve_requests

EXPECTED_SOURCE_SHA256 = "ecfa09248b1a90356d8e48c1c1e93df8cfd6ea2bff700806e98663c4af28d9f4"


def build_report(root: Path | str = Path(".")) -> dict:
    base = Path(root)
    checks = {}

    def check(name: str, status: str, message: str, **details) -> None:
        assert status in {"PASS", "BLOCKED", "WARNING"}
        checks[name] = {"status": status, "message": message, **details}

    source = base / "protocol/source/ABC_Protocol_original.pdf"
    spec_file = base / "protocol/protocol_spec.json"
    source_hash = hashlib.sha256(source.read_bytes()).hexdigest() if source.is_file() else None
    if not spec_file.is_file():
        sections = []
    else:
        spec = json.loads(spec_file.read_text(encoding="utf-8"))
        sections = spec.get("sections", [])
    protocol_ok = (
        source_hash == EXPECTED_SOURCE_SHA256
        and len(sections) == 18
        and [s.get("id") for s in sections] == list(range(1, 19))
    )
    check("original_italian_protocol",
          "PASS" if protocol_ok else "BLOCKED",
          "Original PDF SHA-256 and all 18 ordered sections verified" if protocol_ok
          else "Original PDF/hash or 18-section specification is incomplete",
          original_sha256=source_hash, section_count=len(sections))

    prerequisites = {
        "AGENTS.md": base / "AGENTS.md",
        "abc-universal-start": base / ".agents/skills/abc-universal-start/SKILL.md",
        "abc-canva-product-queue": base / ".agents/skills/abc-canva-product-queue/SKILL.md",
        "original-couture-skill": base / ".agents/skills/abc-couture/SKILL.md",
        "bridge-cli": base / "bridge/cli.py",
        "bridge-nl-parser": base / "bridge/natural_language.py",
        "bridge-archive-registry": base / "bridge/data/archives.json",
        "bridge-selection-queue": base / "bridge/data/queue.json",
    }
    missing = [label for label, path in prerequisites.items() if not path.is_file()]
    check("new_chat_bootstrap",
          "PASS" if not missing else "BLOCKED",
          "A new GitHub-connected Codex task can read the existing skills and queue"
          if not missing else "New chat bootstrap missing required files",
          missing=missing)

    registry_file = base / "bridge/data/archives.json"
    queue_file = base / "bridge/data/queue.json"
    archives = read_json(registry_file).get("archives", {}) if registry_file.is_file() else {}
    items = read_json(queue_file).get("items", {}) if queue_file.is_file() else {}
    check("archive_catalogue",
          "PASS" if archives else "BLOCKED",
          "Durable verified Canva archive IDs available" if archives
          else "No registered Canva archives",
          archives_registered=len(archives))

    problems = []
    for key, item in items.items():
        try:
            if key != selection_id(item["design_id"], item["page_number"]):
                problems.append(key + ": selection ID mismatch")
            elif item["design_id"] not in archives:
                problems.append(key + ": archive not registered")
            elif not 1 <= item["page_number"] <= archives[item["design_id"]]["page_count"]:
                problems.append(key + ": page number outside archive")
            elif item.get("final_approved") is True:
                problems.append(key + ": user approval improperly set")
        except (KeyError, TypeError, ValueError):
            problems.append(key + ": invalid stored selection fields")
    check("persistent_selection_queue",
          "PASS" if not problems else "BLOCKED",
          "Selections are stable across chats when committed to GitHub"
          if not problems else "Queue integrity invalid",
          current_selections=len(items), issues=problems,
          selections=[{"id": key, "status": item.get("status"),
                       "page_id": item.get("page_id"),
                       "image_assets": len(item.get("source_assets") or [])}
                      for key, item in items.items()])

    examples = [
        ("D&G 2025 Dresses Slide 7", "DAG3UN1vDCU"),
        ("Agent Provocateur 2025 Bikinis Slide 5", "DAG3sTYCwx4"),
    ]
    resolver_pass = True
    for phrase, expected_id in examples:
        try:
            result = resolve_requests({"archives": archives}, parse_requests(phrase))
            resolver_pass &= (
                result["status"] == "READY_TO_SELECT"
                and result["resolved"][0]["design_id"] == expected_id
            )
        except (IndexError, KeyError, ValueError):
            resolver_pass = False
    check("natural_language_resolution",
          "PASS" if resolver_pass else "BLOCKED",
          "Bilingual brand/year/category/slide matching works against registered archives"
          if resolver_pass else "Could not uniquely resolve expected archive references",
          example_queries=len(examples))

    ready = sum(bool(item.get("original_media_verified")) and item.get("status") == "ready_for_abc"
                for item in items.values())
    missing_media = sum(not item.get("original_media_verified", False) for item in items.values())
    check("original_reference_images",
          "PASS" if items and missing_media == 0 and ready == len(items) else "BLOCKED",
          "All selections have verified reference image bytes" if items and ready == len(items)
          else "Original reference image files not verified for queued products",
          ready=ready, missing=missing_media)

    # This environment variable is checked for presence only: it is never read
    # into a report or logged. Presence is NOT proof that OAuth has sufficient
    # scopes, that the token can refresh, or that a live export succeeds.
    token_configured = bool(os.environ.get("CANVA_ACCESS_TOKEN"))
    check("canva_live_media_export",
          "WARNING" if token_configured else "BLOCKED",
          "OAuth token is configured but successful live Canva export is not proven"
          if token_configured else
          "Codex cloud has no proven authorized Canva OAuth session or live export",
          token_configured=token_configured, live_export_verified=False)

    v008 = base / "review_deliverables/v008/ABC_AP01_v008_QC_REPORT.json"
    qc = json.loads(v008.read_text(encoding="utf-8")) if v008.is_file() else {}
    couture_ok = (
        qc.get("four_view_couture_illustration_verified") is True
        and qc.get("factory_pattern_ready") is True
        and qc.get("final_release") == "ABC-FINAL — APPROVED"
    )
    check("full_18_section_couture_dossier",
          "PASS" if couture_ok else "BLOCKED",
          "Full ABC dossier has verified four-view art and factory-ready evidence"
          if couture_ok else
          "Existing AP-01 v008 was structural review only; four-view illustration and manufacturing release remain blocked",
          existing_review_pages=qc.get("pages"),
          protocol_status_counts=qc.get("protocol_status_counts"),
          final_release=qc.get("final_release"))

    selection_ready = all(checks[name]["status"] == "PASS" for name in (
        "original_italian_protocol", "new_chat_bootstrap", "archive_catalogue",
        "persistent_selection_queue", "natural_language_resolution",
    ))
    production_ready = (
        selection_ready
        and checks["original_reference_images"]["status"] == "PASS"
        and checks["canva_live_media_export"]["status"] == "PASS"
        and checks["full_18_section_couture_dossier"]["status"] == "PASS"
    )
    return {
        "report_type": "ABC_COUTURE_ENGINE_READINESS",
        "branch_required": "abc-experimental-quality-gate-v1",
        "selection_engine_ready": selection_ready,
        "full_automatic_canva_to_dossier_ready": production_ready,
        "do_not_self_approve": True,
        "checks": checks,
        "recommendation": (
            "Use fresh Codex chats to select archive references and manage the "
            "persistent queue. A separately authorized Canva export plus source "
            "fidelity inspection and completed original ABC dossier pipeline "
            "are still required for end-to-end production."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = build_report(args.root)
    data = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(data, encoding="utf-8")
    print(data)


if __name__ == "__main__":
    main()
