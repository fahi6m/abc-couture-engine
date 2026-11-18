# ABC Canva → Product Queue → Codex (v0.1)
  
**Status: IMPLEMENTED selection storage + source-metadata evidence; ORIGINAL CANVA MEDIA EXPORT / CODEX PRODUCTION INTEGRATION NOT YET CONNECTED.**

This is an additional workflow, **not an amendment** to the original Italian ABC Protocol. Leave `protocol/source/ABC_Protocol_original.pdf`, `AGENTS.md`, `config/artwork_locks.json`, and `.agents/skills/abc-couture/SKILL.md` untouched. Do not change existing user prompts, Canva designs, the main branch or the backup branch.

## ব্যবহারকারীর সহজ Workflow (বাংলা)

১. Canva-তে আপনার Original Master Presentation আগের মতোই থাকবে। একবার Archive ID শনাক্ত হলে আর Archive PPTX Upload করতে হবে না **শুধু Product নির্বাচন করার জন্য**।

২. এই ChatGPT Conversation-এ Canva ও GitHub দুটোই সংযুক্ত থাকলে লিখুন:

```text
ABC ADD: D&G Dresses — Slides 12, 25
```

অথবা:

```text
ABC ADD: Agent Provocateur Bras — Slide 4
```

Assistant-এর কাজ: Connected Canva দিয়ে সঠিক Archive ও Page Metadata যাচাই করা; Connected GitHub দিয়ে `bridge/data/queue.json`-এ স্থায়ী Selection Record Commit করা; Original Source Design একদম অপরিবর্তিত রাখা। Selection শুধু Queue-তে ঢুকবে, Final PDF স্বয়ংক্রিয় হয়ে গেছে বলে দাবি করা যাবে না।

৩. পরে অন্য দিন আবার ১, ২, ৩ বা ১০টি Slide নির্বাচন করতে পারবেন। Stable ID `CANVA-<design ID>-P<page 4 digits>` ব্যবহার করে Duplicate আটকানো হবে।

৪. `ABC LIST` বললে Pending, Media Missing, Ready, Processing, Completed বা Blocked—যেটি সত্য সেটিই দেখাতে হবে।

৫. `ABC RUN` বললে **শুধু verified original photographs থাকা Product** Codex-এর জন্য Job তৈরি করতে পারবে। Canva Connected tools এলে অনুমোদিত full-resolution original asset export যোগ করতে হবে; তার আগে ফাইল Import/Export-এর বিকল্প পথ ব্যবহার করে সত্যিকারের Image Bytes ও Hash যাচাই করতে হবে।

## Architecture

```text
Canva originals (READ ONLY)             GitHub experimental branch             Codex cloud
┌──────────────────────────┐            ┌─────────────────────────────┐        ┌──────────────────────────┐
│ Presentation + page ID   │ --metadata->│ bridge/data/archives.json   │        │ Existing ABC Engine      │
│ Native asset name + size │ --metadata->│ bridge/data/queue.json      │ -----> │ checks verified sources  │
│ Image files *NOT YET*    │            │ catalogue snapshots        │        │ produces draft + QC      │
└──────────────────────────┘            └─────────────────────────────┘        └──────────────────────────┘
               │                                     │                                    │
               └── future approved media export ─────┴─────────────> media hash gate ───┘
```

## Data sources and known archive IDs

The initial `bridge/data/archives.json` was populated from the user's connected Canva account on 2026-11-18:
- `DAHXbMwp7YM`: D&G Dresses 2026, 80 Canva pages
- `DAHakNlhv2M`: D&G T-Shirts & Sweatshirts, 110 pages
- `DAHakeoO184`: D&G Skirts, 209 pages
- `DAHav7Hja-g`: Agent Provocateur Bras, 129 pages
- `DAHaU58nBLg`: Agent Provocateur Nightwear, 72 pages
- `DAHaTIUl5e4`: Agent Provocateur Clothing, 58 pages
- `DAHaWzmJ5yU`: Agent Provocateur Swimwear, 95 pages
- `DAHaj1dG1V4`: D&G Swimwear, 84 pages

These are **page counts, not validated unique-product counts**. Multiple product pages, covers, duplicates, or split designs may exist. Register more Canva collections as the user selects them.

`bridge/catalogue/DAHXbMwp7YM_slide_0012_metadata.json` is a **read-only diagnostic reference**, not a queued user choice: the corresponding Canva page ID, five image asset IDs, native dimensions and visible price text were actually retrieved, but no actual image files or comprehensive garment identity were exported.

## Codex Cloud commands / developer interface

From a Codex task with the experimental branch available:

```bash
python -m bridge.cli catalogue
python -m bridge.cli add --design-id DAHXbMwp7YM --pages 12 25
python -m bridge.cli list
python -m bridge.cli status
```

**Commit `bridge/data/queue.json`** to persist selection across cloud sessions. Codex cannot magically see the connected Canva app from this ChatGPT conversation; a selection's metadata must be explicitly transferred to GitHub (the assistant with connected apps can do that).

When a real Canva page has been inspected and a JSON snapshot has been saved to `bridge/catalogue/`:

```bash
python -m bridge.cli capture --selection-id CANVA-DAHXbMwp7YM-P0012 --snapshot bridge/catalogue/DAHXbMwp7YM_slide_0012_metadata.json
```

This results in `needs_original_media`, **not** `ready_for_abc`.

Only after legitimately obtained originals with source provenance and SHA-256 have been placed under a known relative repository/workspace location, can a trusted agent populate the `original_file_path`, `original_sha256` and `source_state=ORIGINAL_VERIFIED` fields. Then:

```bash
python -m bridge.cli verify --selection-id CANVA-DAHXbMwp7YM-P0012 --root .
python -m bridge.cli job --selection-id CANVA-DAHXbMwp7YM-P0012 --output bridge/jobs/selected-product.json
```

A passing **file checksum check means the received file bytes match their recorded checksum**, not that Canva's original upload has been authenticated cryptographically, or that the garment's manufacturing dimensions are known.

## Current technical limitations

- Canva connector in this ChatGPT session exposes saved Canva design/page content, text, thumbnails, and embedded asset metadata, but **does not currently provide a supported raw-original download operation**. The signed thumbnail URLs are short-lived and are **not suitable for manufacturing-quality references**. Do not save these transient URLs as durable source images.
- The user's **GitHub-connected Codex task does not have Canva tools**. This bridge transfers durable metadata through GitHub but does not transfer the Canva connection or OAuth tokens.
- A permanently unattended Canva → GitHub media export needs separately authorized Canva API/app access and a secure token-handling strategy. **Do not ask for personal Canva passwords or put OAuth tokens into repository files.**
- `ABC ADD` in this ChatGPT conversation is a convenient user-facing request; a linked assistant action must commit the registry/queue change. It is **not an automatic app command installed in every ChatGPT or Codex session**.
- Selected PDFs, editable patterns, final high-resolution illustrations, and production approvals are **not generated by this queue**. Original Italian ABC Protocol's 18 sections are the source of truth for actual dossiers.
- Until the full media path is implemented and tested, label a job `needs_original_media` or `blocked`. Never claim `ABC-FINAL — APPROVED` without the user's explicit acceptance.

## Safety and preservation

Preserve source Canva presentations without editing; no paid APIs, unknown browser scripts or access tokens. If the repo branch moves, re-read the current queue and use current GitHub blob SHA when updating so concurrent selections are not lost. Design/page ID uniquely identify reference selections; if an existing Canva slide is edited, explicitly version/revalidate its source metadata before relying on it for a dossier.
