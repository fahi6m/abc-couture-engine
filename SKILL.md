# ABC Couture production skill

Version: **1.0.0 (reference analysis; production activation conditional)**
Date: 2026-12-22
Repository: `fahi6m/abc-couture-engine`
Trigger: `ABC PROTOCOL START`

## Authority and recovery

1. Read repository `AGENTS.md`, `references/manifest.json`, `config/abc_protocol_runtime.md`, this file, `PAGE_MAP.md`, `QC_CHECKLIST.md`, and `CHANGELOG.md`. Keep the original Italian 18-section protocol unchanged. The protocol path mentioned in `AGENTS.md` is absent from the verified main tree at this version; obtain and verify it before asserting protocol compliance.
2. The approved **default** structural authority remains `references/fixed/ABC_Claramae_6_Page_Structural_Reference.pdf`, SHA-256 `0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39`, six A4 landscape pages. Do not silently edit the manifest or replace this default.
3. User-designated recovered visual master for this analysis: `ABC_Agent_Provocateur_10_Products_PARTIAL.pdf`, Library ID `libfile_745db26a30488191944fda9861c72fc5`, [persistent Library location](https://chatgpt.com/library?file_id=libfile_745db26a30488191944fda9861c72fc5&account_id=personal), backing file ID `file_00000000dfe08210b8961babefab2835`, 41,940,658 bytes, SHA-256 `30fdc7d0b102bc9a574cd1660311db867168db267970b7b987b808476928cdfb`, 53 A3 landscape pages, each 1190.55 × 841.89 pt. Reacquire the exact Library item and verify bytes, page count and dimensions before using. The filename includes `PARTIAL` because the corpus contains incomplete generated sets.
4. For a future garment run, use the repository default unless the user explicitly designates this 53-page reference as that **run's** structural override. The current request designates it for skill extraction; it does not amend the repository's permanent default. If the user does designate it for a run, choose a matching complete 5- or 6-page **role sequence** in `PAGE_MAP.md`, disclose any gaps and resolve the size conflict (A3 corpus versus A4 default) in the run manifest. Do not copy product imagery or construction from the example.
5. Only the new garment's supplied PDF/photos, confirmed measurements, swatches and fitted-sample evidence authorize product claims. Reference illustrations, photos, examples and their generic verification-register entries are never evidence for a different garment.

## Required inputs

- New garment PDF or original photos with identity and source filenames; current source page/image IDs and hashes.
- If available: front/back/side, inside, close-ups, colour and material specifications, measurements, tolerances, sample and fit records. Missing items become UNKNOWN; do not invent.
- Explicit run-specific choice if the user wants to override the default structural reference. No garment dossier starts from this first-run analysis alone.

## Workflow

1. Preflight: verify pinned default per manifest; verify the active selected reference byte hash, page count, dimensions and rendered pages. Record authority order and any override. Stop on mismatch or missing authoritative file.
2. Inventory current garment evidence page by page; preserve original files. Record a source identifier for each observation. Build an Evidence Register with `VERIFIED` (direct source/confirmed measurement), `INFERRED` (plausible, reason plus limitation), and `UNKNOWN` (no support). Repo aliases `OBSERVED`, `INFERRED / TBC`, `PROPOSED / TBC`, `UNSEEN / TBC`, `LAB MUST CONFIRM` may be used, but never turn TBC into a verified claim.
3. Select page roles from `PAGE_MAP.md`; build garment-specific illustration, design/material, workmanship, pattern/assembly study, atelier verification register and unchanged-photo page only where their source and output requirements can be met. Four views require evidence-consistent identity/colour; unseen views must be labeled inferred study and cannot appear verified. Separate added styling. Never reuse example garment panels, colour, fibre or hardware.
4. Technical boards: encode cut/stitch lines, notches, matching letters, grain/stretch direction, seams, assembly order and POM only to the extent supported; show unknown quantities, geometry, tolerances, fibre, closure interiors and seam allowances as TBC. A concept pattern is explicitly unscaled. Factory-ready requires verified measurements, construction and fitted-sample validation; otherwise label study/concept and block factory-ready release.
5. Preserve original imagery; check source native pixels and effective placed PPI. Draw technical linework as editable vector where possible. Keep an editable source separately and verify editing by reopening and changing a test copy. A raster board inside a PDF is **not** an editable technical drawing. Do not call upscaling original resolution.
6. Render each exported page and compare with the active reference's role, ordering, headings, placement, source imagery, legibility and dimensions at print size. Use `QC_CHECKLIST.md`; capture per-page PASS/FAIL/UNKNOWN and source evidence. Verify PDF opens, page count, native pixels, effective PPI, font rendering, editable deliverable and ZIP integrity when applicable.
7. Deliver only when all required checks pass. If not, list exact blockers and the evidence or repair needed. Do not label incomplete, pilot or concept work final. Record failures and proposed reusable checks in a run-local log. Reusable rule changes require owner approval, version bump and regression against the approved default and accepted outputs.

## Acceptance criteria

- Explicit authority and exact hash recorded; source and master roles separated.
- Every required page present in correct order and intended size; corresponding source page citation and visual comparison logged.
- Garment-specific facts trace to evidence; unknowns remain visible; original images unchanged.
- Four-view, technical/pattern, materials, assembly and verification content meet the selected role requirements, or the dossier is blocked rather than released as complete.
- The export opens and all required editable features actually work. An A3 600-DPI raster would be approximately 9921 × 7016 pixels; PDF page dimensions alone and a metadata DPI tag do not prove this. The current 53-page example does not satisfy that resolution/editability gate.

## Current scope and unresolved conditions

This package documents the 53-page corpus in the **existing** repository. It is not a replacement engine, installed personal skill, or alteration to the pinned A4 default. The corpus has partial sets and is unsuitable as a universal pass exemplar; see `PAGE_MAP.md` and `QC_CHECKLIST.md`. The original Italian protocol path cited by repository instructions is not present on main, and no current garment has been supplied for production.
