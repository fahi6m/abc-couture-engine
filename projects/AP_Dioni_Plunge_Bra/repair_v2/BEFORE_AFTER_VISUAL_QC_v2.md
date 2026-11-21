# Dioni v2 page-by-page visual QC

Baseline PDF SHA-256: 6aa2665a713bdda52df8256caaf5009b9af1a02ce37fdf2c4aca698d99a95ea7

Reference: 53 A3 pages validated by `python -m engine.abc_visual_reference`; AP-01 pages 1–6 used for board roles.

| New page | Before | After | State |
|---|---|---|---|
| 1 Cover | same pixels as baseline | unchanged | PRESERVED / PARTIAL |
| 2 Four-view | same pixels as baseline | unchanged | PRESERVED / PARTIAL |
| 3 Technical flats | small generic flat | large garment-only illustrated candidate plus actual flatshots | PARTIAL |
| 4 Construction studies | text boxes, no enlarged drawing | four enlarged drawn studies; hidden layers proposed | PARTIAL |
| 5 Concept patterns 1–4 | few schematic pieces | four editable cut-piece outlines, notches; fit TBC | PARTIAL |
| 6 Concept patterns 5–7 | no separate board | three editable concept pieces; physical sample TBC | PARTIAL |
| 7 Material register | thin table | coded swatches and evidence states; fibre/Pantone TBC | PARTIAL |
| 8 Product specification | thin table | full source-grounded chart | PASS / INFORMATION |
| 9 Source photos 1–3 | metadata, no photos | three original verified images | PASS / SOURCE |
| 10 Source photos 4–6 | delivery status only | three original verified images | PASS / SOURCE |
| 11 18-section gate | not present | PASS/PARTIAL/BLOCKED matrix | PARTIAL |

## Release blockers

- Four-view reused from existing 1536 × 1024 study, not newly rendered. Close inspection against real Dioni photos is still needed; added beige skirt is styling, not product.
- New illustrated technical and construction candidates are visually specific but image-generated motif/internal layer geometry is not confirmed by a sample. Accuracy is PARTIAL.
- Concept SVG patterns have separate editable geometry but no validated dimensions, seam allowance, grading, grain or stretch. Not factory-ready.
- All six actual official photos are downloaded, 1440 × 1800 px each, decoded and hash-verified.
- Existing first two PDF pages are pixel-identical to the original.
- No ABC-FINAL approval. Owner and atelier review required.
