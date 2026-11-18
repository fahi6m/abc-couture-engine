---
name: abc-canva-product-queue
description: Use when a user says ABC ADD, ABC LIST, ABC STATUS, or ABC RUN for existing Canva fashion-archive slides. Persist selections in GitHub without changing the original Italian ABC Protocol. Explain that Canva tools available in ChatGPT do not automatically work inside Codex.
---

# ABC Canva Product Queue — additive workflow

This is an optional convenience skill. Never edit, replace or weaken the 18-section Italian ABC PDF, original user prompts, AGENTS.md, existing skill, or locked artwork. Never modify Canva source presentations.

The persistent queue is `bridge/data/queue.json`. Registered archives are in `bridge/data/archives.json`. The implementation is `bridge/queue.py`, accessible from Codex Cloud via `python -m bridge.cli`. Documentation: `docs/ABC_CANVA_BRIDGE_BN.md`.

## In ChatGPT when both Canva and GitHub connectors are available

If user says `ABC ADD: D&G Dresses — Slides 12, 25`:

1. Look up the actual Canva archive design ID, exact page count and pages via Canva read-only tools. Verify that page numbers exist; do not infer page contents from the title alone.
2. Fetch current GitHub JSON at `bridge/data/archives.json` and `bridge/data/queue.json` on `abc-experimental-quality-gate-v1`; never use stale copies.
3. Add selections idempotently using `CANVA-<design_id>-P0000` IDs, or ask Codex Cloud to run `python -m bridge.cli add --design-id ... --pages ...` and commit the queue. The ChatGPT connector can update the exact JSON using current blob SHA.
4. Store any Canva page ID, original asset IDs, native dimensions and visible text **as metadata**. Original image bytes do not come from the thumbnails or their expiring URLs.
5. The status remains `metadata_pending` or `needs_original_media` until actual original files have been imported, checked, and hashed.
6. Report the GitHub queue update and accurate status. Never say an ABC PDF has been generated unless it truly exists.

If user says `ABC LIST` or `ABC STATUS`, read current persistent queue directly from GitHub rather than memory. If user says `ABC RUN`, only create the Codex work order after `verify_original_media` passes; do not self-approve the dossier.

## In Codex Cloud when Canva is unavailable

Never claim `@Canva` is accessible. Read current `bridge/data/archives.json` and `bridge/data/queue.json`, and run `python -m bridge.cli catalogue`, `add`, `list`, `status` as appropriate. A file's GitHub URL or temporary Canva thumbnail is not the original high-resolution image.

The queue is a selection manifest, not a substitute for verified original references. A production job must not launch when its source state is `needs_original_media`. No paid services, password requests or repository-stored OAuth credentials.

When the user changes their selection days later, append to the existing queue. Never reset completed projects, never duplicate IDs. Refer to the existing `abc-universal-start` skill for all garment categories and use the authoritative original Italian ABC PDF for dossier contents.
