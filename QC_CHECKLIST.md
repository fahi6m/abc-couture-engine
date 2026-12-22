# ABC Couture QC checklist

Version 1.3.0 | Scope: one new garment run. Record PASS, PARTIAL, FAIL or UNKNOWN, evidence locator, checker, date and corrective action for **each** item. Every required section must PASS before final delivery; PARTIAL/FAIL/UNKNOWN blocks a final claim. Protocol pages below are physical pages of the verified 12-page `ABC - Protocol .pdf` (SHA-256 `ecfa09248b1a90356d8e48c1c1e93df8cfd6ea2bff700806e98663c4af28d9f4`). The 53-page visual example and default reference have separate roles.


## Owner-approved default visual dossier — v1.3.0 (2026-12-22)

This is the current default for ABC PROTOCOL START. It takes precedence over older conflicting guidance for the owner's visual dossier; the original Italian protocol remains unchanged and full 18-section / factory-ready compliance is a separate release class.

- Layout source: exact existing six-page A4 landscape Claramae PDF, re-confirmed by ABC_PROTOCOL_REFERENCE(7).pdf (Library ID libfile_62d189474c1c8191b97c4e7e0117166e; SHA-256 0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39). Do not alter it.
- Locked reusable four-view model: ABC_Agent_Provocateur_Vitoria_Dossier_4view illustrators(1).jpeg (Library ID libfile_c41ec9441c3c8191a7550b22a994a52b; [original image](https://chatgpt.com/library?file_id=libfile_c41ec9441c3c8191a7550b22a994a52b&account_id=personal); SHA-256 558c3e6c3ff9604394ca157f64271b7dc8be4f8135c725bbf4bd5e59963a0d42; 367635 bytes; 1536 x 1024 px). Retrieve and verify original bytes before every run. Reference is the exact four-view composite (front, true profile, three-quarter, back). Use it as the image-edit base, never a text-only regeneration. Preserve face, long wavy brown hair, skin tone, apparent height, body proportions/build, anatomy, each pose, view order, spacing, white background and clear platform footwear. Change only the garment; product source governs all new garment details. Never carry over Vitoria garment motifs or treat Vitoria briefs as part of a bra-only source; use clearly identified neutral coverage if necessary. Compare untouched regions and figure landmarks with the anchor; any material change fails model continuity QC. A generative edit is not guaranteed pixel-identical.
- One separate PDF per product, six required pages in exactly this order: (1) four-view locked-model illustration; (2) Design and Materials: detailed garment-only drawn front/back, genuinely separated component illustrations, enlarged details, coded swatches, colour/trim table and source/styling inset; (3) Workmanship and Decoration: annotated detail drawings, motif, edge, straps/hardware, closure and layer/section study, TBC where unseen; (4) Pattern and Assembly: garment-specific separated concept shapes, line legend, notches/directions, layer and closure studies, illustrated sequence, POM/fit fields TBC if absent; (5) Atelier Verification Register; (6) all original photographs. Extra pages only when needed/requested. No added standalone cover by default in this owner visual format.
- Absence of measured sizing or fit does not block the owner visual dossier. Mark unmeasured pieces NOT TO SCALE / PROPOSED TBC, and unseen construction UNKNOWN. Factory-ready claims or full Italian protocol compliance still require their distinct verification. Do not treat repeated photos, generic identical shapes, or text-only assembly as satisfactory technical illustrations.
- Before release, inspect every rendered page side by side with corresponding layout reference and check dense technical illustration, serif header, hierarchy, panels, source fidelity, typography, print legibility and native pixels. Check all four model views against the locked anchor and current source. Block if any required visual board, source fidelity, or model continuity gate fails. No claim of 600 DPI, editability, exact pixel preservation or production readiness without actual verification.

## Mandatory HD/HR check — v1.3.0

Execute the canonical workflow in `SKILL.md` (Mandatory high-definition / high-resolution production workflow). The owner-approved 600 effective native PPI target and visual crispness checks are separate from the existing six-page layout, source-fidelity, and factory-ready gates. Required raster placement PPI = corresponding native pixels × 72 / placed points, checked on both axes. Full A4 landscape 600-DPI raster minimum 7016 × 4961 px; A3 landscape override 9922 × 7016 px. A 600-DPI export render does not fix low-resolution embedded assets. Preserve originals, vector text/linework and approved model; never upscale as proof of original quality.


## Owner visual acceptance ledger

| Check | PASS |
| --- | --- |
| V01 layout | Six separate roles in each product PDF, A4 landscape, corresponding attached reference pp. 1–6. |
| V02 model | Original anchor hash and pixel dimensions verified; all four figures retain landmark positions, anatomy, facial identity, hair, pose, and styling; garment-specific edits only. |
| V03 design | Genuine separate illustrated components, front/back flats, enlarged details and swatches, p. 2. |
| V04 workmanship | Annotated detailed garment-specific illustration, not repeated source-photo thumbnails, p. 3. |
| V05 pattern/assembly | Distinct source-informed concept shapes and illustrated assembly, no generic geometry; TBC joins, p. 4. |
| V06 register | Product-specific codes and labels, TBC where absent, p. 5. Missing fit/measurements alone does not fail visual release. |
| V07 photos | All unchanged original source photos, p. 6. |
| V08 visual and export | All pages visually compared, no layout clipping or missing visual roles; actual file opens; honest resolution/editability. |
| V09 HD/HR | All HD01–HD06 checks pass or a separately owner-approved, explicitly disclosed run-specific exception exists; no false native 600 DPI claim. |

Record all V01–V09 before owner visual release, separately from the existing 18-section factory-compliance ledger.

## V09 High-definition / high-resolution acceptance ledger

| Gate | PASS condition |
| --- | --- |
| HD01 preflight | Intended output page dimensions retained, placement sizes and required native px calculated before generation. |
| HD02 originals | Native source photos preserved and hash checked; no fake higher-resolution substitutes or downsampling; verify effective PPI per placement. |
| HD03 generated illustrations | Required four-view and detail rasters are genuinely native ≥600 effective PPI on each axis; anchor/garment fidelity independently passes. Vector text/drawings remain vector. |
| HD04 technical boards | Crisp costuming contours, vector linework/text where possible; enlarged details depict actual supported features; at print size and 200–400% zoom labels and seams remain readable, no blur or pixelation. |
| HD05 export | No silent raster flattening or downsampling; check actual embedded resolution, page geometry, image fidelity and readable output reopened; optional raster proof 600 DPI separately. |
| HD06 release | All required gates PASS. If a source/asset falls below target, FAIL/BLOCKED pending higher-resolution input or documented run-specific exception with measured values and owner's approval. Never label an exception as 600-DPI native compliance. |

Record one row per raster placement, including crop/rotation: `page | asset ID/hash | provenance | native px W×H | embedded px W×H | placed pt W×H / transform | native PPI X/Y | embedded PPI X/Y | visual status | decision | correction`. Vector-only content is N/A for native PPI; verify actual vector paths/text and print legibility, not a rasterized image of vector shapes. A 600-DPI rasterized PDF may contain lower-resolution art and must not be mistaken for native compliance.



## Preflight

| ID | Check / pass condition | Source | Status |
| --- | --- | --- | --- |
| Q00 | Record active master, immutable filename, Library/repository locator, byte count, SHA-256, page count, dimensions; verify actual bytes. If using 53-page master, verify 41,940,658 bytes, SHA-256 `30fdc7d0b102bc9a574cd1660311db867168db267970b7b987b808476928cdfb`, 53 pages and A3 landscape; if default, verify six A4 pages and manifest hash. | pp. 1–53; repo manifest | |
| Q01 | Explicit run-specific override recorded if 53-page structure used; Italian protocol and fixed Claramae PDF not modified. Verify original protocol's Library copy by SHA-256; repo `protocol/source/...` path is missing on verified main. | protocol §§1–18; repo AGENTS.md/manifest | |
| Q02 | Current garment source is present, pages/photos rendered and logged; source image hash, pixel size, view angle, garment identity and original file reference recorded. | source gallery examples pp. 6, 11, 17, 22, 28, 33, 38, 43, 48, 53 | |
| Q03 | Evidence Register covers every claim with VERIFIED + locator, INFERRED + support/limits, or UNKNOWN. No example garment details transferred. | pp. 5, 10, 16, 21, 27, 32, 37, 42, 47, 52 | |

## Page-by-page gate

Use one row per output page: `output page | protocol section | reference role/page | expected title/order | dimensions | source facts | photo provenance | editability | print legibility | PASS/PARTIAL/FAIL/UNKNOWN | evidence | corrective action`. The Italian protocol's separate cover and four minimum boards govern the order; `PAGE_MAP.md` supplies visual examples, not waivers.

| ID | Role and pass condition | Source | Status |
| --- | --- | --- | --- |
| Q10 | Four-view sheet: same garment and consistent figure across front, true profile, three-quarter, back; labels, uncropped body, aligned scale; inferred unseen details labeled, not VERIFIED. Missing sheet fails. | pp. 1, 12, 18, 23; gaps pp. 10, 21, 32, 37, 42, 47, 52 | |
| Q11 | Design/material sheet: garment-only front/back, genuinely separate components, enlarged visible details, code-to-position register, original photo inset; added styling separate; composition/Pantone TBC unless supplied. | pp. 2, 7, 13, 24, 29, 34, 39, 44, 49; missing pp. 18–22 | |
| Q12 | Workmanship: motif shape/repeat and front/back/face/reverse consistent with source; layer, edge, bow, strap/hardware and closure studies labeled; hidden mechanisms and stitches TBC. | pp. 3, 8, 14, 19, 25, 30, 35, 40, 45, 50 | |
| Q13 | Pattern/assembly: identifiable pieces and relations, cut versus stitch, match/notch, grain/stretch, layer/closure and proposed sequence; POM/fit checklist; unscaled concept visibly marked. Missing internals, seam allowance, geometry and fit TBC. Sparse p. 41 is insufficient as a complete factory pattern. | pp. 4, 9, 15, 20, 26, 31, 36, 41, 46, 51 | |
| Q14 | Register: material IDs map to *this* garment's drawing; claims supported; unknown fibre, repeat, Pantone, dimension and construction TBC; no repeated AP example text; blockers and status explicit. | pp. 5, 10, 16, 21, 27, 32, 37, 42, 47, 52 | |
| Q15 | Photo gallery: all original images included and numbered with provenance, source colour/proportion preserved, no fabricated photo or mislabeled crop. Do not infer five photos if source has another count. | pp. 6, 11, 17, 22, 28, 33, 38, 43, 48, 53 | |
| Q16 | Header, product code, local page number, body boundaries, figure edges, panel captions, tables and labels are readable at actual A3/A4 print size. Examine rendered output with eyes, not only extracted text. | pp. 1–53 | |
| Q17 | Separate visual cover uses a supplied original source, ABC identification, accurate look/page count and index; cover does not stand in for four-view sheet. Minimum 1 + 4 × looks; add pages for density. | protocol §§2–4, pp. 1–3 | |
| Q18 | Each technical supplemental page carries couture name, ABC code, number and small actual source image; keep complete technical illustrations and label crops DETAIL. | protocol §§9,17, pp. 5–6, 11 | |

## Original 18-section compliance ledger

Create this ledger anew for **each** garment/release. The supplied `ABC_18_SECTION_COMPLIANCE.json` has SHA-256 `533a34d023b3b9cbc50c56ec729c0df36a7f4cbe566c6f9125c5beb3303d610e` and refers to a historical bra dossier, with 7 PASS and 11 PARTIAL; it is neither the immutable protocol nor proof for this run. Its `source_protocol_sha256` does match the recovered Italian PDF. Never copy its statuses or the generic phrase “see PDF and editable files” as evidence. For each section record `section, protocol page, output page/object, garment source page/image, status, evidence, unresolved reason, corrective action`. `PASS` requires the requirement and verifiable locator; `PARTIAL` means some deliverable exists but remains unverified or incomplete; `FAIL` means absent/contradicted; `UNKNOWN` means verification is unavailable.

| Section | Protocol page | New-run check (PASS condition) | Status |
| --- | --- | --- | --- |
| 01 Objective | 1 | All requested looks and actual visible details documented without invented additions. | |
| 02 Page quantity | 1 | Separate cover + at least four boards per look; no fixed cap; all needed supplemental pages. | |
| 03 PDF sequence | 1–2 | Cover → four-view → technical/pattern/materials → workmanship → original images; per-look/total numbers, index and links correct. | |
| 04 Visual cover | 2–3 | Large genuine supplied image, title, ABC/identity, look and page counts; separate from four-view. | |
| 05 Couture illustration | 3 | Same adult fictional model, four full-height views in specified order, true side distinct, consistent garment; no photo or register on sheet. | |
| 06 Technical/pattern/material | 3–4 | Full front/back flats, distinct 2D pieces and relationships, cut/stitch/joins, notches/grain, swatches, source inset; NOT TO SCALE if unmeasured. | |
| 07 Workmanship/construction/accessories | 4–5 | Enlarged drawn joins/sections, actual closures and accessories, numbered garment-specific assembly, POM/QC, source inset; not prose-only. | |
| 08 Original images/comparison | 5 | All pertinent real originals included without recolouring/retouching; source provenance and any useful crop identified. | |
| 09 Supplemental boards | 5–6 | Add pages when density/readability demands; technical page has code, number, small actual original. | |
| 10 Garment fidelity | 6 | Type, number of pieces, silhouette, volume, length, openings, layers, motif/colour/accessories matched to current source. | |
| 11 Model/drawing style | 6–7 | Same fictional adult figure (25+), consistent anatomy, approved ink/Copic style; no model identity copied; compare locked anchor if available. | |
| 12 Transparency/coverage | 7 | Openings/mesh/lace/lining correctly separate; opaque skin-tone foundations distinct as ADDED STYLING, not original pattern. | |
| 13 Textiles/lace/embroidery/prints | 7–9 | Each distinct surface has enlarged coded study, correct visible motif/repeat/placement; unreadable detail TBC; no generic substitute. | |
| 14 Shoes/accessories | 9 | Protocol's platform footwear default or explicit user override applied consistently; adaptation labeled ADDED STYLING / PROPOSED, accessory source separated. | |
| 15 Fabric/trim/colour register | 9–10 | Codes, placement, transparency, fibre source/status, swatches, Pantone system or TBC, optional weight/stretch/recovery; codes reconcile across boards. | |
| 16 Construction/measurements | 10 | OBSERVED/INFERRED/PROPOSED/UNSEEN/LAB confirmation distinguished; no invented measurement, allowance, hidden construction or factory-ready pattern. | |
| 17 Definition/layout | 10–11 | Native pixels and effective PPI measured; no fake 4K/8K or upscale claim; horizontal white pages, margins, usually ≤4–6 major studies; legibility checked. | |
| 18 Final control/delivery | 11 | All looks, four views, technical parts, originals, numbering, evidence statuses and opening checks pass; one complete PDF, with editable source separately as required. | |

## Export and release gate

| ID | Check / pass condition | Source | Status |
| --- | --- | --- | --- |
| Q20 | Open exported PDF in a second reader, verify exact count, order and points dimensions. A3 landscape = approximately 1190.55 × 841.89 pt; A4 landscape default = approximately 841.89 × 595.276 pt. | pp. 1–53; repo manifest | |
| Q20a | Apply minimum 1 + 4 × number of looks, plus extra pages when needed. The default six-role Claramae example would normally become at least seven output pages with the separate cover; this does not alter its six-page source PDF. | protocol §§2–4, pp. 1–3; visual corpus pp. 1–6 | |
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
- **UNKNOWN:** "unchanged original" photographic claims are printed in this PDF, but original upstream photo bytes were not available for comparison. Physical construction and fit are explicitly TBC. The Italian protocol source named in repo AGENTS.md is absent from verified main tree, but an exact-hash Library copy has been found and checked.
- **FAIL against original protocol if copied literally:** the 53-page example has no separate visual cover; its five-page partial sets lack required sheets. A new run must add cover and missing work rather than declare these omissions compliant (protocol §§2–5, pp. 1–3).
