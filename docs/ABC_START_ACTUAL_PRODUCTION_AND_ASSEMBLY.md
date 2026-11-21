# ABC START — Actual Couture Production and Final A3 Assembly (Codex Cloud)

This is a working instruction for the EXISTING ABC engine, not a replacement engine, protocol or demo.

## Read and preserve
- `AGENTS.md`
- Original Italian `protocol/source/ABC_Protocol_original.pdf`
- `protocol/protocol_spec.json` and approved artwork locks
- Approved Claramae structural reference `references/approved/ABC_AP01_Claramae_Original_6_Page_A4_Reference.pdf`, SHA-256 `0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39`
- `engine/abc_production_handoff.py`
- `engine/abc_assemble.py`
- `engine/abc_fidelity_review_gate.py`
- `docs/IMAGE_GENERATION_WORKFLOW.md`

## Workflow for user's "ABC START"
1. Resolve current message's actual attached source file bytes with the already implemented `engine.abc_start` / attachment manifest route; never use the permanent style/structural PDF as new garment input.
2. Execute source intake, verify every original photo checksum, and load **every** `production_jobs/ABC-SRC-*_PRODUCTION_JOB.json`. One garment/slide = one separate look unless source evidence supports grouping.
3. Continue immediately with **actual artwork production**, not another job manifest. For each look invoke the authorized Codex image generation capability in conversation with (a) the locked ABC style anchor, (b) this look's actual source images, (c) the six-page Claramae board roles. Generate exactly four visually distinct front/true-side/three-quarter/back couture views. The actual garment must match the source. Save image candidates with native pixel dimensions and SHA-256. Do not copy Claramae garment design or another look's art.
4. Generate garment-specific front and back technical artwork, detailed construction studies and actual editable concept-pattern SVG pieces. Label seams, unknown internal details, fibre composition, sizing and industrial fit TBC. Never claim factory-ready patterns based on a photo.
5. Supply a source-grounded material/trim/colour register JSON and product-specification JSON, retaining factual source/evidence notes, not fabricated manufacturer specifications.
6. Create one assembly manifest per look. See the existing **real Dioni example** `projects/AP_Dioni_Plunge_Bra/ABC_DIONI_ASSEMBLY_CANDIDATE_MANIFEST.json`. It has local relative paths to `four_view`, `technical_flats`, `workmanship`, `patterns`, `materials_register`, `product_specification`, and hash-checked `source_images`, plus the exact Claramae and Italian Protocol hashes and `release_state=CANDIDATE_REVIEW`.
7. Run `python -m engine.abc_assemble --manifest <each real look manifest> --output <unique empty output directory>`. It assembles authentic input assets into **cover + 6 mandatory structural boards**, preserving pattern SVG vector content and original photograph bytes, writing a 7+ page A3 PDF, QC JSON, and integrity-checked ZIP.
8. Render and inspect **all** PDF pages at 150–200 DPI. Inspect garment-fidelity, four view distinctions, print density, true technical geometry, and layout against Claramae page by page. Rework generated artwork/technical assets if incorrect. Do not accept automated PDF validation as visual or atelier approval.
9. Verify all 18 original Protocol sections and record PASS/PARTIAL/BLOCKED with real evidence. Run `engine.abc_fidelity_review_gate` with actual original files, comparison reports and locks. Do not grant `ABC-FINAL — APPROVED` absent owner approval; missing source or failed visual fidelity blocks promotion.
10. Deliver the actual A3 PDF, ZIP, editable patterns, source audit and images to the owner's configured Drive folder when connected and verify upload/readback. Never invent Drive URLs, never overwrite owner originals.

## Reproduce current actual artwork assembly
The Dioni candidate has already been reproduced on GitHub Actions using the six **verified real** source photographs, reusable Dioni four-view study, Dioni-specific front/back technical candidate, construction candidate, seven editable SVG concept pieces and specification/material registers.

```bash
python -m engine.abc_assemble \
  --manifest projects/AP_Dioni_Plunge_Bra/ABC_DIONI_ASSEMBLY_CANDIDATE_MANIFEST.json \
  --output outputs/DIONI_A3_CANDIDATE_vNext
```

This creates a review candidate, NOT a new or approved four-view drawing. The existing Dioni four-view includes additional beige styling and has unresolved garment fidelity. Do not call it a factory-ready or owner-approved master.

## Acceptance
A fully automatic `ABC START` production path is not proven until **an actual NEW garment** (not merely the existing Dioni fixture) goes from the user attachment through newly generated authentic art, true technical/pattern boards, seven-or-more page A3 dossier, full 18-section fidelity review and verified owner delivery. The repository's Python `engine/provider.py` remains unconfigured for standalone image generation; Codex must use its own authorized image-generation tool when available. Never pretend that `abc_assemble` generates fashion artwork by itself.

If tool access is genuinely blocked, report the specific blocked stage, preserve completed assets and continue everything independent that is possible. No sample-only success report.
