# ABC / Agent Provocateur 10-Product Reference — Visual Forensic Review

**Scope:** Source-grounded reverse engineering of the owner's supplied six-page partial reference and the already-preserved 53-page, ten-look PDF library. This is a visual **DESIGN CONTRACT**, not a replacement of the authoritative Italian 18-section ABC Protocol.

## Inputs checked

1. **Newly uploaded:** `ABC_Agent_Provocateur_10_Products_PARTIAL(1).pdf`, SHA-256 `0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39`, 6 pages, landscape A4 (841.89 × 595.28 pt). It contains **ONE LOOK**, `ABC-AP-01 / Coeur de Creme / Claramae Balconette Bra`, notwithstanding the filename “10 Products”.
2. **Permanent in-repository visual corpus:** `references/approved/ABC_AP_10_Product_Visual_Part_01_Pages_01-28.pdf` and `references/approved/ABC_AP_10_Product_Visual_Part_02_Pages_29-53.pdf`. They preserve the **exact preexisting Git binary blobs** without recompression or alteration, 28 + 25 = **53 landscape A3 pages**, containing 10 looks. The uploaded 6-page A4 document follows the same **Claramae AP-01 six-board content** as the first six pages of this A3 library; the documents are **not byte-identical** and have different page sizes. The uploaded six-page original is fingerprinted in the JSON contract; the canonical A3 copy is in Git.
3. **Unchanged higher authority:** `protocol/source/ABC_Protocol_original.pdf` (18 Italian sections). The repository artwork locks continue to govern any approved illustration asset.

**Verifiable exact-byte backup of the user-uploaded six-page A4 file (private Google Drive):** https://drive.google.com/file/d/1cuM_Uf9x-JUC5t3MGOd6Opm92vZHJG0M/view . Do not claim this Google Drive file was committed byte-for-byte into Git. The in-repository A3 first-six-page equivalent is the canonical default visual guide.

**Optional one-file 53-page A3 compilation (from immutable in-repository parts):**

```bash
python -m engine.abc_visual_reference --assemble "outputs/reference/ABC_AP_10_PRODUCTS_FULL_REFERENCE_A3.pdf"
```

This creates an output **reference**, not the current garment source or a completed dossier. Check the returned SHA-256 and audit result. The source reference part files are never overwritten.

## Six-page exemplar: page-by-page, based on the actual six-page PDF

| Ref page | Observed visual structure | What a new garment dossier must carry over |
|---|---|---|
| **1 — Four-view illustration** | White wide board; fine black and warm-beige ink illustration; four consistent full-length adult figures in a single horizontal row; **FRONT, TRUE SIDE PROFILE, THREE QUARTER, BACK**; high/clear platform shoes and generous whitespace. | Exactly four real couture **drawings** of the **current garment** on one premium board. A side view must be a true profile, not a rotated 3/4 view. Match silhouette, cup/band/straps, trims, visible front/back details, colour and figure scale; clearly mark unseen views proposed/TBC. |
| **2 — Design, materials, flats** | Large **front and back garment-only views**, separately diagrammed component breakdown, fabric/trim/colour code grid, oversized motif/bow/hardware details, left-side source-photo evidence and an **ADDED STYLING** zone. | Visually dense editorial technical sheet with genuinely garment-specific front/back **flats** and useful annotated breakdowns, not repeated fashion figures or generic paragraphs. Keep styling additions separate from the garment. |
| **3 — Workmanship and decoration** | Large garment technical front/back, enlarged lace motif, bow attachment, strap/ring/adjuster, construction-layer/underwire seam cutaway and hook-and-eye back closure; small observed material swatches. | Multiple close-up, source-grounded **drawn construction studies** with callouts, stitch and layer logic; no unrelated boilerplate. Distinguish observed exterior from proposed internal workmanship. |
| **4 — Pattern and assembly** | Numbered **distinct 2D pattern pieces** (cup sections, ruffle, underwire channel, side/back band, straps and elastic), cut/stitch/notch/grain legend, layer sections, **six illustrated assembly steps**, points-of-measure TBC matrix and fit/QC checklist. | Real editable **concept cut-piece shapes**, not merely an outline labelled 'pattern'. Piece counts, mirroring, grain, stretch, notches and joining relationships must be legible. Unverified measurements and allowances remain TBC. |
| **5 — Atelier verification** | A text-rich, clean secondary board with materials M01–M03, colour estimates, source-vs-proposal registers, process checks, unknown composition/Pantone/fit and explicit **NOT PRODUCTION-READY** language. | Supplementary confirmation register and assembly protocol, consistent with the technical drawings and source; do not invent lab specifications. |
| **6 — Source-image comparison** | Five **unchanged** original photo cutouts: three model views and two garment-only front/back flatshots, accurately labelled and aspect-preserved. | One or more boards with **every actual** supplied current-product image and provenance; no synthetic replacement, no Canva thumbnail passed off as original-resolution image. |

**Important nuance:** This visual exemplar starts directly with the four-view artistic board; the **original Italian protocol separately requires a visual photographic cover** and full mandatory boards. The contract must merge both authorities correctly (cover + four required boards, supplementary pages as necessary), never silently omit the cover to mimic the example's six-page order. A six-page reference is **not** a six-page limit.

## Ten-look reference inventory (53 full A3 pages)

| Look | Product | Pages | Reliability |
|---|---|---|---|
| ABC-AP-01 — Coeur de Creme | Claramae Balconette Bra | 1–6 | **Preferred complete-looking reference** |
| ABC-AP-02 — Coeur Ouvert | Claramae Ouvert | 7–11 | **PARTIAL GENERATED SET** explicitly shown |
| ABC-AP-03 — Rubans de Creme | Claramae Suspender | 12–17 | Six-board exemplar, source fidelity not independently verified |
| ABC-AP-04 — Coeur Leger | Claramae Thong | 18–22 | **PARTIAL GENERATED SET** explicitly shown |
| ABC-AP-05 — Crinoline Ivoire | Claramae Mini Skirt | 23–28 | Six-board exemplar, source fidelity not independently verified |
| ABC-AP-06 — Dentelle Nocturne | Delphina High Neck Bra | 29–33 | **PARTIAL**, unavailable generated sheets |
| ABC-AP-07 — Corolle Noire | Delphina Ouvert | 34–38 | **PARTIAL**, unavailable generated sheets |
| ABC-AP-08 — Liens de Minuit | Delphina Suspender | 39–43 | **PARTIAL**; proposed cutting relations present on page 41 |
| ABC-AP-09 — Fleur Nocturne | Delphina Thong | 44–48 | **PARTIAL**, unavailable generated sheets |
| ABC-AP-10 — Ruff de Minuit | Mindie High Neck Bra and Choker | 49–53 | **PARTIAL**, unavailable generated sheets |

**Seven looks are explicitly marked partial**: AP-02, AP-04, AP-06, AP-07, AP-08, AP-09, AP-10. Never treat them as approved or complete. Even the three complete-*appearing* references are design examples, **not** evidence of production-ready patterns, unobserved seams or verified fit.

## Root cause of bad pages in Dioni (known constraints, not an invented visual audit)

The owner states the first two pages of the generated 10-page Dioni A3 review are `kind of good`, while pages 3–10 are unacceptable. This is a user review, **not** a claim that the PDF has been independently pixel-compared here. Earlier ABC source handoff was only an evidence-reviewed placeholder; the actual reference standard needs:
- A large **full garment-specific technical sheet**, not little text boxes.
- **Construction zooms** and technical diagrams for actual Dioni strapping, cups, embroidery, fastening, elastics, stitching, cut/assemble method and trims, with source-grounded TBC boundaries.
- Real proposed **shape-based editable pattern pieces** keyed to Dioni's structural components, not generic bra doodles.
- Fabric/trim register drawn from Dioni's own verified details, **never copy Claramae lace/heart motifs or decorative components**.
- Photo provenance/unchanged source board, and evidence/fidelity QC; missing six real photo bytes is still a blocker.
- **No invented beige mini-skirt** as a product fact. If foundation covering is used for illustration, label `ADDED STYLING — NOT DIONI PRODUCT`, and never obscure the garment.
- Do not mark hidden side/back hardware `OBSERVED` unless genuinely visible in Dioni's current photos. Use `PROPOSED / TBC` labels and a physical-sample handoff.
- Never replace exact previous acceptable first/second page bytes without explicit correction rationale. Repair only pages 3+ in a **versioned output**, no destructive in-place overwrite.

## Reference-driven rendering standard

1. **Genuine source intake:** `ABC START` resolves the newly attached PDF/PPTX/images or authorized full-byte Canva export, and records SHA-256 for each current-source image. **Current attachment is content authority; the reference PDFs are layout/technique authority only.**
2. **Locked protocol + look grouping:** read all 18 sections before output. Preserve one engine, one workflow, and separate garment dossier per product.
3. **Visual production, not scaffolding:** actual illustrated front/true-side/threequarter/back and front/back flats; editable pattern piece geometry, supported construction close-ups, material swatches and quality checks.
4. **Research-mode fidelity:** classify all details `OBSERVED`, `INFERRED / TBC`, `PROPOSED / TBC`, `UNSEEN / TBC`, or `LAB MUST CONFIRM`. The 53-page examples are not Dioni product evidence.
5. **Technical art preflight:** large visuals occupy the majority of the board; all labels are readable at normal A3 zoom; no missing geometry, clipping, crossed callouts or tiny swatches; consistent style, whitespace, stroke weights, number/figure indexing and black/cream/Petrol reference colouring as appropriate.
6. **Source image preflight:** every current-source photo embedded unchanged or clearly labelled resolution/availability blocker. Never upscale/claim authentic native detail; report actual effective PPI.
7. **Quality verification:** compare each generated page against (a) original Dioni garment evidence and (b) relevant AP-01 exemplar board; check **actual visible drawings and diagrams**, 18-section compliance, manual visual review, PDF/ZIP integrity. Programmatic textual/schema tests are only **structural** and cannot certify fashion illustration fidelity or production readiness.
8. **Preservation + deliverability:** versioned repair PDF, editable vector pattern assets, source-image manifest and per-page QC report, final ZIP; original PDF and saved Canva designs unchanged.
9. **Gate failure:** if drawings, original bytes or source-grounded pattern pieces are missing, preserve completed evidence and say `BLOCKED` or `SOURCE_REVIEW_NOT_FINAL`, **never** claim professional ABC final approval.

## In-repository integration

- `references/approved/ABC_AP_10_Product_Visual_Part_01_Pages_01-28.pdf`
- `references/approved/ABC_AP_10_Product_Visual_Part_02_Pages_29-53.pdf`
- `references/approved/ABC_AP_10_PRODUCT_VISUAL_CONTRACT.json`
- `engine/abc_visual_reference.py` — hashes, page order, look grouping, A3 format, partial marking and header validation.
- The normal `engine.abc_start` entry point validates this permanent corpus before new input is processed.
- The user's current actual new PDF/PPTX remains a **different input**; NEVER pick reference PDFs as the current job.

**Source caveat:** A PDF can visually contain illustrated cutting pieces yet still be a flattened image. It is not automatically an editable manufacturing pattern. The new Dioni job must supply separately editable, labelled conceptual vector objects and avoid unverified pattern grading and cutting claims.
