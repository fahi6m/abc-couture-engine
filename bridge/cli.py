"""Cloud/Codex command line interface for Canva -> ABC selection management.

Run in GitHub Actions or Codex's repository workspace; no local Mac needed.
Selections persist only when bridge/data/queue.json is committed to GitHub.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .natural_language import select_from_text
from .canva_export import export_selected_slides

from .queue import (
    BridgeError, add_selection, capture_slide, create_codex_job,
    read_json, register_archive, verify_original_media, write_json,
)

ROOT = Path(__file__).resolve().parents[1]
ARCHIVES = ROOT / "bridge/data/archives.json"
QUEUE = ROOT / "bridge/data/queue.json"


def run(argv: list[str] | None = None) -> dict:
    parser = argparse.ArgumentParser(prog="python -m bridge.cli")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("catalogue", help="List registered Canva archive design IDs")
    sub.add_parser("list", help="List persisted selected product references")
    sub.add_parser("status", help="Summarize all selection states")
    say = sub.add_parser("say", help="Resolve spoken Bengali/English archive and slide selections")
    say.add_argument("request", nargs="+", help="Natural-language text (quote phrases with spaces)")
    say.add_argument("--dry-run", action="store_true", help="Preview matching Canva records without queue changes")
    export = sub.add_parser("canva-export", help="Official OAuth export of selected Canva presentation slides")
    export.add_argument("--design-id", required=True)
    export.add_argument("--pages", required=True, type=int, nargs="+")
    export.add_argument("--output-dir", required=True, type=Path)
    add = sub.add_parser("add", help="Add one or more pages to persistent selection queue")
    add.add_argument("--design-id", required=True)
    add.add_argument("--pages", required=True, type=int, nargs="+")
    register = sub.add_parser("register", help="Add verified Canva archive metadata")
    register.add_argument("--design-id", required=True)
    register.add_argument("--title", required=True)
    register.add_argument("--page-count", required=True, type=int)
    register.add_argument("--category", default="unknown")
    capture = sub.add_parser("capture", help="Attach read-only Canva source metadata JSON")
    capture.add_argument("--selection-id", required=True)
    capture.add_argument("--snapshot", required=True, type=Path)
    verify = sub.add_parser("verify", help="Verify actual original source asset files")
    verify.add_argument("--selection-id", required=True)
    verify.add_argument("--root", type=Path, default=ROOT)
    job = sub.add_parser("job", help="Emit a Codex ABC job after actual original-media checks")
    job.add_argument("--selection-id", required=True)
    job.add_argument("--output", type=Path)
    args = parser.parse_args(argv)

    registry = read_json(ARCHIVES)
    queue = read_json(QUEUE)
    result: dict

    if args.command == "catalogue":
        result = {"archives": list(registry["archives"].values())}
    elif args.command == "list":
        result = {"items": list(queue["items"].values())}
    elif args.command == "status":
        items = list(queue["items"].values())
        result = {"total_selections": len(items),
                  "by_status": {status: sum(i["status"] == status for i in items)
                                for status in sorted(set(i["status"] for i in items))}}
    elif args.command == "canva-export":
        archive = registry.get("archives", {}).get(args.design_id)
        if not archive:
            raise BridgeError("Canva archive not registered")
        if any(page < 1 or page > archive["page_count"] for page in args.pages):
            raise BridgeError("Page outside registered Canva archive")
        manifest = export_selected_slides(args.design_id, args.pages, args.output_dir)
        result = {"export": manifest,
                  "output_dir": str(args.output_dir),
                  "production_ready": False}
    elif args.command == "say":
        result = select_from_text(registry, queue, " ".join(args.request), dry_run=args.dry_run)
        if result["status"] == "SELECTIONS_RECORDED":
            write_json(QUEUE, queue)
    elif args.command == "add":
        records = [add_selection(registry, queue,
                                 design_id=args.design_id, page_number=page)
                   for page in args.pages]
        write_json(QUEUE, queue)
        result = {"added_or_existing": records, "total_selections": len(queue["items"])}
    elif args.command == "register":
        archive = register_archive(registry, design_id=args.design_id,
                                   title=args.title, page_count=args.page_count,
                                   category=args.category)
        write_json(ARCHIVES, registry)
        result = {"registered": archive}
    elif args.command == "capture":
        snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
        if snapshot.get("selection_id") != args.selection_id:
            raise BridgeError("Snapshot selection ID mismatch")
        selected = queue["items"].get(args.selection_id)
        if not selected:
            raise BridgeError("Add the selection before attaching source metadata")
        if (snapshot.get("design_id") != selected["design_id"]
                or snapshot.get("page_number") != selected["page_number"]):
            raise BridgeError("Snapshot must refer to the same Canva design and page")
        item = capture_slide(queue, args.selection_id,
                             page_id=snapshot["page_id"],
                             visible_text=snapshot.get("visible_text"),
                             source_assets=snapshot["source_assets"])
        write_json(QUEUE, queue)
        result = {"captured": item}
    elif args.command == "verify":
        item = verify_original_media(queue, args.selection_id, root=args.root)
        write_json(QUEUE, queue)
        result = {"checked": item}
    elif args.command == "job":
        item = queue["items"].get(args.selection_id)
        if item is None:
            raise BridgeError("Selection not found")
        result = create_codex_job(item)
        if args.output:
            write_json(args.output, result)
    return result


def main(argv: list[str] | None = None) -> int:
    try:
        result = run(argv)
    except (BridgeError, KeyError, json.JSONDecodeError, OSError) as exc:
        print(json.dumps({"error": str(exc), "status": "BLOCKED"}, ensure_ascii=False),
              file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
