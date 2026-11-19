---
name: abc-source-fidelity-gate
description: Use for every ABC Couture dossier or source-vs-drawing repair before claiming final delivery, production quality, four-view accuracy, or artwork approval. Mandatory source-to-art comparison and native print-density checks. This is an additive guard, not a replacement for the original Italian ABC Protocol.
---

# ABC Source-Fidelity Production Guard

**Original source authority** remains `protocol/source/ABC_Protocol_original.pdf` and `protocol/protocol_spec.json` (all 18 sections). Do not modify original instructions or locked artwork.

Before launching a dossier from a PDF/PPTX:
1. Verify physical source image bytes, source-derived dimensions, original document provenance and native pixel count. PDF-embedded image streams are **not necessarily** the brand website's original masters. Preserve their SHA-256 and unmodified evidence.
2. Extract the source views and classify factual image coverage. Photograph of an oblique worn angle does NOT prove a `true_side` couture illustration.
3. Write a garment-specific **feature-fidelity map**: silhouette, original garment count, cup/neckline, scalloped edge, actual print/lace/embroidery location, trims, straps, centre bridge, lining/transparency and back closure. Compare exact supplied source crops against each rendered garment view. `PARTIAL` and `TBC` are not `PASS`.
4. Keep apparel items separate. If a bra source is photographed with matching briefs, reflect that styling when relevant but record the brief as a distinct garment / ADDED STYLING, not a pattern piece belonging to the bra.
5. Generate four **complete** fine-ink/Copic couture figures on a white A3 landscape board in the existing approved style anchor: front, real side, three-quarter, back, consistent fictional adult model age 25+. New image candidates are NOT automatically approved; keep old locked image SHA-256 and compare to the actual first ABC anchor.
6. Render editable vector flats and **separately editable 2D proposed pattern pieces**, with observed and proposed components in different layers. A visually plausible schematic does not establish manufacturing measurements, fit, grading, elastic recovery, seam allowances, hardware sizes or a factory pattern.
7. Preserve the unedited original photos on the mandatory Board 4. Print quality must cite actual native pixels and effective PPI; resized 576x720 source thumbnails do not become 300 PPI masters by upscaling.
8. Check every A3 PDF page at visual review size for clipped figures, deformed proportions, source-photo omissions, weak labels, numbering/index errors and missing boards.
9. Run a **separate** machine-readable release gate in the Codex cloud workspace:
   `python -m engine.abc_fidelity_review_gate path/to/dossier.pdf --compliance path/to/18_section.json --output path/to/ABC_SOURCE_FIDELITY_QC.json --source-file path/to/source1.jpg`
   Pass actual reviewed view and feature JSON when independently verified; the gate defaults to blocked when data is missing.
10. Do not declare DONE, `ABC-FINAL — APPROVED` or `FACTORY READY` without actual complete evidence and explicit owner/atelier approval. Unit tests passing do not prove production readiness. Deliver real partial artifacts when blocked.

## Vitoria 2026 source-fidelity regression

In v001, the 9-page Vitoria Bra review correctly retained five 576x720 PDF image streams and a four-view 1536x1024 illustration, but drew nude briefs instead of berry/ivory styling, generalized rather than matched embroidery, used simplistic schematic flats and only ~108 effective PPI for the fashion board. A source-constrained v002 candidate restores matching styling, adds a front/reverse evidence atlas, a source-backed editable vector front flat and feature mismatch register. These do not fix the native source resolution, verify a locked style anchor, supply exact embroidery geometry or create atelier-ready patterns. The release stays **NOT APPROVED**.

For any other brand, category or year, apply the same source-vs-art gate. Do not hardcode Vitoria as the only supported garment.
