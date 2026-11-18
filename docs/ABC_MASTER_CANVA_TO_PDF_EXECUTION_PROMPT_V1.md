# ABC COUTURE ENGINE — CANVA-TO-FINAL A3 PDF MASTER EXECUTION PROMPT (V1)
  
**Purpose:** Paste this entire instruction into a NEW Codex Cloud chat connected to the existing GitHub repository. This is an additive work order; it does not replace or weaken any original ABC instruction.

## Identity, scope and immutability
- Existing repository: `fahi6m/abc-couture-engine`.
- Work ONLY on `abc-experimental-quality-gate-v1`. Do not switch to `main`, overwrite backups, or start a new unrelated project.
- Read first: `AGENTS.md`, `protocol/source/ABC_Protocol_original.pdf`, `protocol/source/ABC_Protocol_original.it.txt`, `protocol/protocol_spec.json`, `.agents/skills/abc-couture/SKILL.md`, `.agents/skills/abc-universal-start/SKILL.md`, `.agents/skills/abc-canva-product-queue/SKILL.md`, `config/artwork_locks.json` and `docs/IMAGE_GENERATION_WORKFLOW.md`.
- Verify the original Italian protocol PDF SHA-256 is `ecfa09248b1a90356d8e48c1c1e93df8cfd6ea2bff700806e98663c4af28d9f4`.
- The Italian 18-section original PDF is always authoritative. This V1 work order is implementation guidance, not a new protocol. Preserve every original Canva design, original reference photograph, original prompt, locked image, and earlier output.
- Do all supported work in the cloud; do not instruct me to run anything on my Mac. No hidden charges, no scraping of private Canva URLs, no sharing Canva access tokens in chat or source control.

## Actual pending references — already selected in persistent GitHub queue
Process these as TWO independent garment dossiers, in queue order, NOT as one combined look:
1. Dolce & Gabbana — Dresses 2025 — master Canva design `DAG3UN1vDCU`, page 7, selection `CANVA-DAG3UN1vDCU-P0007`. A non-destructive one-page working copy `DAHbSHiLQOU` was created for metadata inspection; it has FIVE source image asset IDs and is not a substitute for verifying actual image bytes.
2. Agent Provocateur — Bikinis 2025 — Canva design `DAG3sTYCwx4`, page 5, selection `CANVA-DAG3sTYCwx4-P0005`; THREE source image assets are recorded.
- Read live `bridge/data/archives.json` and `bridge/data/queue.json` and preserve all current work, statuses and IDs. Do not re-add duplicates or fabricate metadata.

## Stage 1 — Restore new chat and evaluate real environment
- Run `python -m bridge.readiness` and existing regression tests, but treat passing unit tests as a software check, NOT a claim that Canva export, source images, four-view couture artwork or final PDFs exist.
- Review executable code and product chart/rendering capabilities. Report what truly runs and what is missing.
- Continue the actual two queued jobs. Do not stop after saying "Queue saved" or showing a theoretical plan.

## Stage 2 — Canva acquisition and proof of original photos
- First inspect whether a legally authorized Canva connection and user-approved, securely stored `CANVA_ACCESS_TOKEN` are actually available in THIS Codex environment. ChatGPT's connected Canva plugin is NOT automatically accessible to Codex.
- If an official Canva OAuth connection already exists with sufficient permissions, use `bridge/canva_export.py` / `python -m bridge.cli canva-export --design-id <ID> --pages <N> --output-dir <DIR>` to export ONLY selected slides as actual PPTX. Verify the Canva export job, downloaded bytes, PPTX integrity, extracted photo assets, mapping to the selected slide, and page text. Build a file-by-file SHA-256, original dimensions and provenance manifest.
- If OAuth does not exist, check for an already available, user-authorized original Master PPTX or image archive accessible to the Codex environment and resolve the selected page(s) from there. The one-page Canva working copy is merely a separate design in Canva; it is not automatically downloaded.
- If no authorized real media transport exists, explicitly mark `BLOCKED — CANVA_ORIGINAL_MEDIA_ACCESS`. Never use expiring thumbnails as full-resolution originals. Do NOT pretend that stored Canva asset IDs, rendered previews, API success mocks or GitHub metadata are downloaded photographs. Present the precise one-time Canva authorization or specific source-file access action needed.
- Existing Canva uploads may themselves be screenshots. Preserve them faithfully and describe them as Canva-uploaded source/reference images; do not falsely claim they are original designer website masters.
- For every image: verify bytes, decoding, aspect ratio, pixel dimensions, orientation, relevant garment visibility, source view and checksums. Note if a crop, screenshot or small reference is inadequate. Never upscale and claim native resolution improved. Do not replace inaccessible reference images with generated images.

## Stage 3 — Product identity + charts BEFORE the artistic boards
For EACH selected slide, make a source-grounded PRODUCT SPECIFICATION CHART, preferably on a readable page immediately after the visual cover or as a separate introduction/supplement (do not replace or clutter mandatory Board 1). Include:
- Stable ABC Project/Look ID, source Brand, Category, Archive Year, Canva Design ID, Source Page, original Master Link, reference asset count, garment/product name, SKU/item code, colour/variant, price and currency **only if actually documented**, source URL if supplied.
- Component breakdown, silhouette, length, neckline, straps, closures, fabric/trim evidence and accessories, source/provenance per fact, observed vs TBC, missing views.
- Source photo contact sheet with labels; do not mix illustrated, generated or sourced visuals without labels.
- Keep a distinct **FABRIC, TRIM & COLOUR REGISTER** with codes F01/F02, T01/T02 etc.; component/placement, construction/texture/finish/transparency, fibre % or `COMPOSITION TBC — LAB / SUPPLIER TO CONFIRM`, visual colour swatch, `PANTONE TBC` where no verified system/suffix exists, evidence/source, weight/width/stretch/recovery/thickness/repeat if documented or TBC.
- Produce this chart as editable structured data (JSON/CSV) and render it readably in the dossier. Do not invent price, SKU, composition, supplier, measurements or Pantone.

## Stage 4 — Complete couture illustration and PHOTO/DRAW deliverables
For each *separate* garment:
- Use actual original garment images as the design authority; use `config/artwork_locks.json`'s first black-dress style anchor ONLY for drawing language, not the identity or garment. Verify exact locked SHA-256. Maintain distinct source and generated directories.
- Produce a true high-quality couture fashion illustration on a white horizontal A3 board in fine hand-drawn black ink/Copic style: **FRONT / TRUE SIDE-PROFILE / THREE-QUARTER / BACK**, left to right, same clearly adult fictional woman aged 25+, consistent figure/face/hair/garment/colours, full figure from hair to footwear and consistent scale. True side MUST be distinct from three-quarter. Original photos do not count as drawings.
- Strict garment fidelity: preserve silhouette, original garment type and number of pieces, visible straps, cups, seams, print, lace, embroidery, length, cut-outs, layers, sheerness and accessory evidence. Never hide the garment behind invented additions; any proposed modesty/styling garment must be a clearly separate `ADDED STYLING` item. Follow original protocol footwear instructions for pole-dance platforms, with proposal labels where appropriate.
- No invented back construction: if source shows front only, label back/side as `PROPOSED / TBC` or `UNSEEN / TBC`; do not report those inferred views as visually verified. Do not show a fake four-view check as PASS if actual illustrations are missing.
- Create complete front/back technical flats, separate clearly editable conceptual 2D pattern pieces (with notches, match lines, grain/stretch/cut/seam allowances TBC unless real measurements exist), keyed construction/stitch/closure/lining/zip diagrams, and large fabric/embroidery/print close-up studies grounded in the reference.
- Create separate photographed source/reference board(s) containing EVERY actual supplied image, unchanged, with their file IDs and source labels. Create specific drawn-detail views or exploded studies for construction not visible in fashion illustration.
- The image generation capability may be invoked through Codex tools if actually available; if unavailable, report blocked drawing steps instead of inserting unrelated illustrations, textual placeholders, web stock photos or a false completion statement.

## Stage 5 — Build one complete professional A3 PDF per garment
For EACH independent look, follow the ENTIRE original Italian Sections 1–18; minimum **5 landscape pages**: 1 visual source-photo cover + 4 required boards, plus all additional charts/closeups/register/measurements as needed for readability:
1. Source photographic cover with ABC name/code, actual look count and final page count; clickable index.
2. Board 1 — four **actual couture drawings** (front/true side/three-quarter/back) together.
3. Board 2 — accurate technical garment flats, separately drawn 2D concept patterns, material evidence.
4. Board 3 — construction, stitching, assembly steps, fastening, shoes/accessories with detailed drawings and QC points.
5. Board 4 — all original **source photographs**, with contact sheet and full-size supplements if needed.
6. Product Specification Chart and dedicated `FABRIC, TRIM & COLOUR REGISTER` on separate supplementary pages as necessary. Do not place charts on the full-four-view artistic board.
- Maintain A3 LANDSCAPE, white backgrounds, unclipped complete figures, aspect-preserved images, readable typography, clickable links, correct page numbering, look numbering and separate original-vs-generated labels. Keep diagrams technically plausible and explicitly NOT TO SCALE when unmeasured.
- Generate two separate deliverables (D&G Dress and AP Bikini), not merely a proof-of-concept or generic placeholder PDF. Only produce a combined portfolio PDF if requested after both individual dossiers are ready.

## Stage 6 — Evidence-based QC and final release
For EACH product independently, verify:
- All actual selected source photos are imported and every displayed original remains unchanged/hash-traceable; record if PPTX export changed/compressed them.
- Four drawn views exist, have consistent adult figure, true profile and accurate garment detail. Confirm against available front/side/back originals, not guessed sources.
- Technical flats, concept pattern PIECES (not just flat silhouettes), material & product charts, construction steps and all 18-section requirements exist.
- Native image resolution, effective A3 PDF PPI (no invented "4K/8K"), picture embedding, clickable table of contents, page count, numbering and layout.
- Rendering inspection of every PDF page at usable resolution, plus tests for missing/wrong labels, omitted drawings/photos, clipping, artwork-lock hashes, file integrity and SHA-256.
- Produce: `ABC_<Brand>_<ProductID>_Dossier_A3.pdf`, all source photos (where export permitted), source-photo manifest, generated four-view illustration, technical flat/pattern vector/editable files, product specification chart CSV/JSON, Fabric/Trim/Colour Register CSV/JSON, per-section QC matrix, visual QC, and a complete ZIP.
- If blocked, deliver all authentic partial artifacts and explicit PASS/PARTIAL/BLOCKED evidence. Never call a structural PDF pass a fashion-art fidelity pass. Never claim factory-ready patterns without physical sample and verified measurements. Never output `ABC-FINAL — APPROVED` without my explicit review and acceptance.

## Stage 7 — Delivery and new-chat continuity
- Save work under separate stable project folders on the experimental branch or suitable cloud artifacts. Preserve the original queue and all selected references. Commit only intentional new/changed files, not OAuth secrets or expiring photo URLs.
- Attach the actual generated PDF(s) and output ZIP(s) directly within the supported Codex chat artifact interface, not just a GitHub link or a statement about a file. Include SHA-256, readable links/attachments and a concise English status table.
- On every step, continue automatically as far as permitted. When a true external authorization is missing, identify exactly ONE action that only I can perform, and leave everything else runnable; do not pretend user approval, credential access or unseen photographs exist.
- Final response in Bangla, with filename and technical output labels in English.

**EXECUTE NOW:** Resume the two already-selected references, attempt real Canva source acquisition through authorized available capabilities, verify their image assets and product data, generate every objectively possible chart/drawing/PDF component, run QC and deliver actual files or a precise blocked-stage report. The owner wants practical execution, not another plan, mockup or queue-only result.
