---
name: abc-canva-product-queue
description: Use for natural-language Canva requests such as 'Go to Canva D&G 2025 Dresses slide 7', Bengali 'ক্যানভা থেকে ডলচে গাব্বানা ২০২৫ ড্রেসেসের ৭ নম্বর স্লাইড নাও', ABC ADD, ABC LIST, ABC STATUS, or ABC RUN. Persist selections in GitHub without changing the original Italian ABC Protocol. Explain that Canva tools available in ChatGPT do not automatically work inside Codex.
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

## Direct natural-language selection in the existing Codex cloud chat

Do not ask the user to memorize design IDs. Resolve ordinary spoken instructions like:

- `Canva থেকে D&G 2025 Dresses-এর ৭ নম্বর স্লাইডটা নাও`
- `Canva D&G 2025 Dresses Slide 7, then AP 2025 Bikinis Slide 5`
- `Maison Margiela 2026 Knitwear Slide 7`

Run from the current experimental repository worktree:

```bash
python -m bridge.cli say --dry-run "Canva থেকে D&G 2025 Dresses-এর ৭ নম্বর স্লাইডটা নাও"
python -m bridge.cli say "Canva থেকে D&G 2025 Dresses-এর ৭ নম্বর স্লাইডটা নাও"
python -m bridge.cli list
```

After a successful `SELECTIONS_RECORDED`, commit **only** the updated `bridge/data/queue.json` to the same experimental branch so selections persist across sessions. Never commit OAuth credentials, API output URLs, or secret configuration. Before writing, synchronize the branch and preserve concurrent selection changes; if rebase is needed, merge queue records by stable ID, not by replacing the full file with a stale copy.

If the result is `NEEDS_CLARIFICATION`, inform the user of actual archive choices. Do not silently switch from 2022/2023/2024 to 2025/2026 or confuse different brand archives with the same title.

**Optional authorized Canva media export:** Once the Codex cloud environment has a valid official Canva OAuth token securely injected as `CANVA_ACCESS_TOKEN`, the agent may use:

```bash
python -m bridge.cli canva-export --design-id DAG3UN1vDCU --pages 7 --output-dir bridge/working/DG_2025_DRESSES_P007
```

The exporter only works with an authorized user token, and this ChatGPT session's Canva connection does NOT automatically grant it to Codex. Never ask the owner to paste secret access tokens into chat or source code. The exported PPTX photographs must be verified for native pixel quality, faithful garment details and evidence provenance before couture production; Canva export can re-encode images. The export adapter is NOT a background authorization setup or auto-refreshing OAuth token service.

Do not claim the original 18-section dossier has been generated until verified source images and all required boards exist. The original Italian ABC Protocol remains authoritative.
