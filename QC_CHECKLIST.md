# ABC Couture QC checklist

Version 1.0.0 | Scope: one new garment run. Record PASS, FAIL or UNKNOWN, evidence locator, checker and date for **each** item. Any required FAIL/UNKNOWN blocks final delivery. Source pages refer to `PAGE_MAP.md` and the pinned 53-page PDF; the repository default remains separately governed by `references/manifest.json`.

## Preflight

| ID | Check / pass condition | Source | Status |
| --- | --- | --- | --- |
| Q00 | Record active master, immutable filename, Library/repository locator, byte count, SHA-256, page count, dimensions; verify actual bytes. If using 53-page master, verify 41,940,658 bytes, SHA-256 `30fdc7d0b102bc9a574cd1660311db867168db267970b7b987b808476928cdfb`, 53 pages and A3 landscape; if default, verify six A4 pages and manifest hash. | pp. 1–53; repo manifest | |
| Q01 | Explicit run-specific override recorded if 53-page structure used; original Italian protocol and fixed Claramae PDF not modified. Confirm protocol source actually available, or flag blocker. | repo AGENTS.md/manifest | |
| Q02 | Current garment source is present, pages/photos rendered and logged; source image hash, pixel size, view angle, garment identity and original file reference recorded. | source gallery examples pp. 6, 11, 17, 22, 28, 33, 38, 43, 48, 53 | |
| Q03 | Evidence Register covers every claim with VERIFIED + locator, INFERRED + support/limits, or UNKNOWN. No example garment details transferred. | pp. 5, 10, 16, 21, 27, 32, 37, 42, 47, 52 | |

## Page-by-page gate

Use one row per output page: `output page | source role/page | expected title/order | dimensions | source facts | photo provenance | editability | print legibility | PASS/FAIL | evidence`. Required roles are the selected complete role sequence in `PAGE_MAP.md`; a partial 5-page corpus example is never a waiver.

| ID | Role and pass condition | Source | Status |
| --- | --- | --- | --- |
| Q10 | Four-view sheet: same garment and consistent figure across front, true profile, three-quarter, back; labels, uncropped body, aligned scale; inferred unseen details labeled, not VERIFIED. Missing sheet fails. | pp. 1, 12, 18, 23; gaps pp. 10, 21, 32, 37, 42, 47, 52 | |
| Q11 | Design/material sheet: garment-only front/back, genuinely separate components, enlarged visible details, code-to-position register, original photo inset; added styling separate; composition/Pantone TBC unless supplied. | pp. 2, 7, 13, 24, 29, 34, 39, 44, 49; missing pp. 18–22 | |
| Q12 | Workmanship: motif shape/repeat and front/back/face/reverse consistent with source; layer, edge, bow, strap/hardware and closure studies labeled; hidden mechanisms and stitches TBC. | pp. 3, 8, 14, 19, 25, 30, 35, 40, 45, 50 | |
| Q13 | Pattern/assembly: identifiable pieces and relations, cut versus stitch, match/notch, grain/stretch, layer/closure and proposed sequence; POM/fit checklist; unscaled concept visibly marked. Missing internals, seam allowance, geometry and fit TBC. Sparse p. 41 is insufficient as a complete factory pattern. | pp. 4, 9, 15, 20, 26, 31, 36, 41, 46, 51 | |
| Q14 | Register: material IDs map to *this* garment's drawing; claims supported; unknown fibre, repeat, Pantone, dimension and construction TBC; no repeated AP example text; blockers and status explicit. | pp. 5, 10, 16, 21, 27, 32, 37, 42, 47, 52 | |
| Q15 | Photo gallery: all original images included and numbered with provenance, source colour/proportion preserved, no fabricated photo or mislabeled crop. Do not infer five photos if source has another count. | pp. 6, 11, 17, 22, 28, 33, 38, 43, 48, 53 | |
| Q16 | Header, product code, local page number, body boundaries, figure edges, panel captions, tables and labels are readable at actual A3/A4 print size. Examine rendered output with eyes, not only extracted text. | pp. 1–53 | |

## Export and release gate

| ID | Check / pass condition | Source | Status |
| --- | --- | --- | --- |
| Q20 | Open exported PDF in a second reader, verify exact count, order and points dimensions. A3 landscape = approximately 1190.55 × 841.89 pt; A4 landscape default = approximately 841.89 × 595.276 pt. | pp. 1–53; repo manifest | |
| Q21 | Inspect rendered **every** page at print size for missing artwork, clipping, repeated headings, raster artifacts and incorrect source views. Log each page against `PAGE_MAP.md`. | pp. 1–53 | |
| Q22 | Check placed source image native pixels and effective PPI, not a nominal 600-DPI tag. A3 at 600 DPI is about 9921 × 7016 pixels for full-page raster artwork. If that target is specified and not met, FAIL; preserve vector linework where possible. | measured pp. 1–4, 6, 51 | |
| Q23 | Reopen editable deliverables and alter a **test copy** of linework, text and pattern objects. A PDF with one rasterized board does not pass an editable-vector claim. | measured pp. 1–4, 51 | |
| Q24 | Original imagery/source bytes unchanged (or documented crop of empty background only), extracted/photo hash check available; generated drawings never labeled source originals. | pp. 6, 11, 17, 22, 28, 33, 38, 43, 48, 53 | |
| Q25 | Factory-ready only after verified measurements, construction, material/specification, sample fitting and production tolerances. Otherwise print `CONCEPT / PROPOSED TBC / NOT PRODUCTION-READY` and do not release factory-ready. | pp. 4–5, 9–10, 15–16, 20–21, 26–27, 31–32, 36–37, 41–42, 46–47, 51–52 | |
| Q26 | Package integrity, no placeholders, offline opening and file inventory verified. All required checks PASS before labeling final; missing role or evidence reported as blocker. | pp. 1–53; repo workflow | |

## Measured status of this master (not a new-garment QC result)

- **PASS:** 53 pages opened and visually inspected in sequence; all pages A3 landscape 1190.55 × 841.89 pt; SHA-256 recorded.
- **FAIL as a universal complete exemplar:** Only AP-01, AP-03 and AP-05 show full six-role sequences (pp. 1–6, 12–17, 23–28); AP-04 has illustration but lacks design/material (pp. 18–22); other five-page sets explicitly report missing fashion views (pp. 7–11, 29–33, 34–38, 39–43, 44–48, 49–53). Page 42 says a generated pattern study is unavailable while p. 41 presents a limited proposed cutting study.
- **FAIL for 600 DPI/editable exemplar:** inspected broad raster boards are approximately 97–106 effective PPI (examples pp. 1–4, 9, 51). They cannot establish 600-DPI or editable vector production.
- **UNKNOWN:** "unchanged original" photographic claims are printed in this PDF, but original upstream photo bytes were not available for comparison. Physical construction and fit are explicitly TBC. The Italian protocol source named in repo AGENTS.md is absent from verified main tree.
