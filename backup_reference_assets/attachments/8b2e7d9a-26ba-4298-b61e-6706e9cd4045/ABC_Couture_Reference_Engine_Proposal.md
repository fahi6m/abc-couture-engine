# ABC Couture Engine — Reference-Driven Experimental Build Proposal

**Scope:** Upgrade the EXISTING ABC Couture Engine inside the ORIGINAL Codex conversation and repository. Do not create a replacement repository. Do not freeze the visual design. Do not modify AGENTS.md, SKILL.md, or permanently approved workflow settings.

## Reference documents

1. `ABC_Agent_Provocateur_10_Products_PARTIAL.pdf` — 53-page, 10-product **visual design reference and failure-case dataset**.
2. `ABC - Protocol (1).pdf` — 12-page, 18-section Italian **authoritative functional/completeness protocol**.
3. Future garment photo collections, individual slides, or PDFs — **product-specific source of truth**.

When references conflict: preserve the original Italian protocol's mandatory completeness, fidelity, labeling, and delivery constraints; take typography, grid principles, drawing density, detail-panel organization and visual presentation language from the Agent Provocateur reference. Never reuse a different product's artwork or garment data.

## Audited reference: ten looks

| Code | Reference title | Product | Source PDF pages | Pages | Identified missing generated content |
|---|---|---|---|---:|---|
| ABC-AP-01 | Coeur de Creme | Claramae Balconette Bra | 1–6 | 6 | None explicitly flagged |
| ABC-AP-02 | Coeur Ouvert | Claramae Ouvert | 7–11 | 5 | Four fashion views |
| ABC-AP-03 | Rubans de Creme | Claramae Suspender | 12–17 | 6 | None explicitly flagged |
| ABC-AP-04 | Coeur Leger | Claramae Thong | 18–22 | 5 | Design/materials sheet |
| ABC-AP-05 | Crinoline Ivoire | Claramae Mini Skirt | 23–28 | 6 | None explicitly flagged |
| ABC-AP-06 | Dentelle Nocturne | Delphina High Neck Bra | 29–33 | 5 | Four fashion views |
| ABC-AP-07 | Corolle Noire | Delphina Ouvert | 34–38 | 5 | Four fashion views |
| ABC-AP-08 | Liens de Minuit | Delphina Suspender | 39–43 | 5 | Four fashion views; generated pattern study (manual/vector provisional relationships shown) |
| ABC-AP-09 | Fleur Nocturne | Delphina Thong | 44–48 | 5 | Four fashion views |
| ABC-AP-10 | Ruff de Minuit | Mindie High Neck Bra and Choker | 49–53 | 5 | Four fashion views |

**Evidence caveat:** Missing-sheet labels are declared by the PDF and checked against rendered pages. The PDF calls reference photographs unchanged, but unaltered source fidelity cannot be independently proven without its upstream image assets. Three five/six-page sets have six pages, and seven sets have five. In total six looks lack the four-view fashion plate. No separate mandatory collection cover, overall numbered pagination or clickable look index is present.

## What to preserve visually

- A3 landscape proportion; white paper; discreet thin black rules and generous outer margins.
- Elegant serif look title with ABC code, smaller sans-serif product subtitle, `page / set-total` on top right.
- Neutral black/cream/taupe palette with understated beige section labels and precise technical grids.
- Large garment-only front/back views and component breakdowns/exploded assemblies.
- Textile, lace, embroidery and hardware close-ups with location-linked callouts.
- Clearly separated cutter/pattern-piece 2D studies; cut vs sew lines, grain/stretch arrows, notches, seam annotations, scale disclaimer.
- Layer cross-sections, closure details, step-by-step assembly illustrations and fit/QC tables.
- Small REAL original product photograph on technical sheets; all original references grouped without artificial recoloring.
- Fabric/trim/color register with swatches, verified vs TBC data and styling clearly separated.
- One garment = one look, with per-look titles/codes and coherent design system.

## Ten adversarial findings and build safeguards

1. **Missing fashion plates (6/10)** → Require exact FRONT / TRUE SIDE / THREE-QUARTER / BACK with same imaginary adult model, consistent garment and default platform footwear; hard FAIL otherwise.
2. **Missing design/materials sheet for look 04 and absent generated pattern sheet on look 08** → Require role-based page inventory and reroute through evidence-labeled vector fallback only for technical studies; never silently omit mandatory pages.
3. **No shared visual cover or clickable index** → Build cover, look index/bookmarks, actual full-document page numbering and stable per-look pagination.
4. **Low effective raster print resolution** → Most full-size technical page-art images are 1536×948 pixels placed at roughly 97 effective PPI on A3. Some fashion figures place at roughly 89 PPI. Separate raster artwork from SVG/vector typesetting, and make text/callouts native PDF text. Aim for 300 effective PPI where real assets exist; record actual source pixels/placement PPI and exceptions. Never upscale and call it real detail.
5. **Tiny or malformed lettering within generated artwork** → Generate image artwork without captions; programmatically place all captions, labels, tables, indexes and callouts as sharp vector text and lines.
6. **Overly generic verification records** → Do not copy the same M01–M03 descriptions to every garment. Build look-specific Fxx/Txx swatch/material IDs, specific usage, transparency, composition TBC, Pantone TBC, evidence and measurement/fit checks; cross-reference all plates.
7. **Potentially unsupported details and Pantone numbers** → Evidence classes `OBSERVED`, `INFERRED / TBC`, `PROPOSED / TBC`, `UNSEEN / TBC`, `LAB MUST CONFIRM`; never treat plausible construction, fabric content, exact Pantone code or dimensions as verified.
8. **Artwork can obscure garment-only truth** → Separate exact observed garment from coordinated outfit pieces, proposed coverage and platform shoes. Mark `ADDED STYLING`; exclude from original garment cutting and material BOM.
9. **A reference PDF is not a verified technical pattern** → Proposed unscaled patterns, seam allowances, structural supports and cut quantities require atelier verification. Always show `NOT TO SCALE — NON IN SCALA` and not production-ready warnings where applicable.
10. **False success and unusable delivery** → Independently test generated PDF integrity and visual pages, verify all originals and sources, produce actual final files and share accessible attachments/links if supported. If environment only exposes internal paths, report exactly that blocker; do not assert downloadability or DONE.

## Proposed experimental engine architecture

### Layer A — Input and evidence ledger
- Accept one Canva-export slide PDF / source photos / product image folder / multi-look PDF / existing archive metadata.
- Distinguish product type, true garment components, variants, coordinated outfits and added styling; dedupe source photos by content hash.
- Extract every accessible source image at the maximum actual encoded resolution; retain the unmodified source bytes and source page/image coordinates.
- Record each visible feature as a garment-specific `feature_id`, component ID, source asset ID, supporting crop, view orientation and evidence status.
- Record unseen geometry, composition, Pantone and internal mechanisms as TBC rather than guessing.

### Layer B — Visual-reference design tokens
- Extract the visual grammar from all 53 reference pages without embedding PDF screenshots in the new output.
- Build an editable experimental layout theme: A3 landscape, margins, typography, beige headings, grid modules, caption/callout sizes, neutral color palette, image slots and overflow rules.
- Keep distinct presets for bra, thong, suspender, skirt, dress, set and multi-piece accessory combinations.
- Refuse text/image overlap, clipping, aspect distortion or unreadably dense technical sheets; expand to supplementary pages instead.

### Layer C — Art and technical asset generation
- **Four-view illustration:** Same adult imaginary couture model (25+); FRONT / TRUE SIDE–PROFILE / THREE-QUARTER / BACK; black fine-ink and Copic marker style, not photorealistic/CGI; retain fabric silhouette and motif positions, skin-tone opaque coverage if needed, pole-dance platform shoes marked proposed. Generate native high quality when the permitted environment provides a real supported generator. Otherwise mark gate BLOCKED, retain image slots, and generate the rest of the dossier without falsely claiming full completion.
- **Technical flats:** Garment-only front/back and relevant separate accessory views; preserve real construction proportions.
- **Exploded components and 2D pattern studies:** Distinct pieces, evidence-backed panels, cutting/sewing lines, notches, grain/stretch, matching points, layering, `NOT TO SCALE`, TBC dimensions.
- **Construction drawings:** Specific seam sections, fabric layering, embroidery/mesh edge behavior, bows, underwire, hardware, closures, hem finishes, garment-specific assembly sequence, POM and QC.
- **Textile studies:** Source-backed actual lace/embroidery/print motif, repeat, scale and mapping, enlarged where original resolution supports it; do not fabricate microscopic details.
- **Material registry:** Unique F/T/other codes linked to all drawings, with source and status.
- Put NO textual labels into generated drawing bitmaps; use real PDF text and vector callouts.

### Layer D — Adaptive dossier composition
- **One collection cover** using a real supplied original photograph, with project title, collection brand, looks/page count and clickable index.
- **Per-look core sheets** in the general visual order of the exemplar: (1) four-view fashion plate; (2) design/materials & technical front/back; (3) workmanship/decoration & enlarged construction; (4) pattern/cutting/assembly; (5) atelier evidence/material/measurement verification; (6) all original photographs. Use as many extra sheets as needed to maintain legibility and satisfy the original protocol; never force exactly five or six.
- Source original thumbnails appear on each technical/supplementary page, except where protocol prescribes exclusively four figures on the fashion plate.
- Add final whole-document pagination, per-look page counts, PDF bookmarks and hyperlinks; keep labels consistent.
- Output clean single complete PDF, along with optional individual look PDFs and detailed audit files.

### Layer E — Verification and iteration
- Validate input count, exact original image inclusion, four figure views, true profile distinct from three-quarter, same model identity/scale, footwear and garment fidelity, technical completeness, material codes, TBC labels, reference photo authenticity, PDF pagination and bookmarks.
- Compute actual native dimensions and effective placed PPI for each image; inspect rendered pages and generate a contact sheet.
- Build protocol compliance matrix for ALL 18 protocol sections and a separate 53-page layout-reference comparison.
- Record each gate as PASS / PARTIAL / FAIL / BLOCKED with evidence and page references. No blanket PASS without visual proof.
- Maintain versioned outputs (`V01`, `V02`…) and targeted revision mode for user-requested changes; preserve every existing output.

## Implementation constraints for Codex

- Work inside the SAME Codex conversation and EXISTING ABC Couture Engine repository.
- First inspect existing files, engines, pilots, dependencies and reusable modules. Refactor only what is necessary; do not restart the project, wipe inputs or rewrite functioning components.
- Place all new provisional functionality under a versioned experimental directory (adapt actual path to repository structure). Do **not** modify `AGENTS.md`, `SKILL.md`, or durable defaults.
- Avoid paid APIs, API-key requests or unsupported automated image generation promises. Capability-detect the host's genuinely available image generation and visual checking tools. Make unsupported features explicit BLOCKERS.
- First implement and actually run a **one-look acceptance test** using the best reference look and its available original product photos. Never mistake a visual-reference screenshot for a new garment input. After reporting and user inspection, scale to more looks; do not label the style final until the user explicitly says `ABC-FINAL — APPROVED`.

## Suggested CLI interfaces (adapt names to the repository)

```
abc reference-audit --pdf ABC_Agent_Provocateur_10_Products_PARTIAL.pdf
abc build --input path/to/new-garment.pdf --protocol 'ABC - Protocol (1).pdf' --design-reference ABC_Agent_Provocateur_10_Products_PARTIAL.pdf --mode experimental
abc qc --pdf path/to/generated.pdf --protocol 'ABC - Protocol (1).pdf'
abc revise --run-id <run_id> --feedback feedback.md
```

These are interface targets, not claims that these commands exist. Implement, run and document the real invocation names.

## Acceptance and required deliverables

- A source-verified, successful **single-look test dossier** in A3 landscape with cover and every required sheet, not screenshots of the reference PDF.
- A 53-page design inventory describing each of the exemplar's layouts, plus a product/role/missing-page matrix.
- A functioning, testable experimental dossier builder integrated with the existing project without freezing its style.
- `ABC_REFERENCE_AUDIT.md`, `ABC_PROTOCOL_COMPLIANCE_MATRIX.md`, `ENGINE_ARCHITECTURE.md`, `HIGH_DEFINITION_AUDIT.json`, `SOURCE_EVIDENCE_MANIFEST.json`, `VISUAL_FIDELITY_QC.md`, `VALIDATION_REPORT.md`, `ENGINE_CAPABILITIES_AND_BLOCKERS.md`, `README_EXPERIMENTAL.md`.
- Actual PDF plus individual artifacts when available, and a ZIP of versioned deliverables with SHA-256.
- Final report stating exactly what was implemented and actually executed, what passed, what is incomplete, where files reside, and whether they can truly be downloaded from the current Codex interface.
- Never declare the visual design final, merge it into permanent defaults or use `AGENTS.md`/`SKILL.md` until I explicitly approve a satisfactory sample and authorize permanence.

## EXECUTION INSTRUCTION FOR THE ORIGINAL CODEX CHAT

**Inspect both reference PDFs and existing repository. Write a brief evidence-based audit, then implement the experimental pipeline in the CURRENT task. Run its tests and produce ONE actual garment dossier as an acceptance test. Fix detectable issues; keep unverified design aspects and unavailable image-generation capabilities clearly marked. Do not stop at theoretical planning unless a genuinely blocking requirement prevents implementation. Do not permanently freeze the design.**
