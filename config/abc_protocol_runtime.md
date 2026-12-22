# ABC Protocol Runtime


## Owner-approved default visual dossier — v1.3.0 (2026-12-22)

This is the current default for ABC PROTOCOL START. It takes precedence over older conflicting guidance for the owner's visual dossier; the original Italian protocol remains unchanged and full 18-section / factory-ready compliance is a separate release class.

- Layout source: exact existing six-page A4 landscape Claramae PDF, re-confirmed by ABC_PROTOCOL_REFERENCE(7).pdf (Library ID libfile_62d189474c1c8191b97c4e7e0117166e; SHA-256 0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39). Do not alter it.
- Locked reusable four-view model: ABC_Agent_Provocateur_Vitoria_Dossier_4view illustrators(1).jpeg (Library ID libfile_c41ec9441c3c8191a7550b22a994a52b; [original image](https://chatgpt.com/library?file_id=libfile_c41ec9441c3c8191a7550b22a994a52b&account_id=personal); SHA-256 558c3e6c3ff9604394ca157f64271b7dc8be4f8135c725bbf4bd5e59963a0d42; 367635 bytes; 1536 x 1024 px). Retrieve and verify original bytes before every run. Reference is the exact four-view composite (front, true profile, three-quarter, back). Use it as the image-edit base, never a text-only regeneration. Preserve face, long wavy brown hair, skin tone, apparent height, body proportions/build, anatomy, each pose, view order, spacing, white background and clear platform footwear. Change only the garment; product source governs all new garment details. Never carry over Vitoria garment motifs or treat Vitoria briefs as part of a bra-only source; use clearly identified neutral coverage if necessary. Compare untouched regions and figure landmarks with the anchor; any material change fails model continuity QC. A generative edit is not guaranteed pixel-identical.
- One separate PDF per product, six required pages in exactly this order: (1) four-view locked-model illustration; (2) Design and Materials: detailed garment-only drawn front/back, genuinely separated component illustrations, enlarged details, coded swatches, colour/trim table and source/styling inset; (3) Workmanship and Decoration: annotated detail drawings, motif, edge, straps/hardware, closure and layer/section study, TBC where unseen; (4) Pattern and Assembly: garment-specific separated concept shapes, line legend, notches/directions, layer and closure studies, illustrated sequence, POM/fit fields TBC if absent; (5) Atelier Verification Register; (6) all original photographs. Extra pages only when needed/requested. No added standalone cover by default in this owner visual format.
- Absence of measured sizing or fit does not block the owner visual dossier. Mark unmeasured pieces NOT TO SCALE / PROPOSED TBC, and unseen construction UNKNOWN. Factory-ready claims or full Italian protocol compliance still require their distinct verification. Do not treat repeated photos, generic identical shapes, or text-only assembly as satisfactory technical illustrations.
- Before release, inspect every rendered page side by side with corresponding layout reference and check dense technical illustration, serif header, hierarchy, panels, source fidelity, typography, print legibility and native pixels. Check all four model views against the locked anchor and current source. Block if any required visual board, source fidelity, or model continuity gate fails. No claim of 600 DPI, editability, exact pixel preservation or production readiness without actual verification.

## Mandatory HD/HR stage — v1.3.0

On every `ABC PROTOCOL START`, load the current manifest's `runtime_policy.hd_high_resolution`, the canonical HD/HR workflow in `SKILL.md` and V09 in `QC_CHECKLIST.md`. Before generating artwork calculate native raster dimensions required at 600 effective PPI for each placement. Use high-native-resolution model edits, separate garment-specific detail assets, vector drawings/text and original source photographs; do not modify the pinned model/layout or invent evidence. After layout check image transforms/native vs embedded pixels, inspect each page at print size and 200–400% zoom, validate the export and store a per-placement report. FAIL/BLOCKED on missing native resolution or sharpness, unless the owner authorizes a documented run-specific exception (disclose exact actual values and do not claim true native 600 DPI). Do not release as HD/600 DPI just because a raster proof is rendered at 600 DPI.


## Canonical trigger

`ABC PROTOCOL START` starts production execution when the user has supplied the current garment source files. Unless the user explicitly designates a later structural reference for that run, the structural reference is always:

- path: `references/fixed/ABC_Claramae_6_Page_Structural_Reference.pdf`
- SHA-256: `0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39`
- structure: six A4 landscape pages

The machine-readable authority record is `references/manifest.json`.

## Start preflight

Before production, every run must:

1. resolve the active structural reference from `references/manifest.json`;
2. verify the default file exists and matches its recorded SHA-256, byte size, page count, and page dimensions;
3. inspect all six structural-reference pages and all current garment-source pages;
4. stop with an exact error if the fixed reference is missing or altered, rather than substituting a previous dossier;
5. record the active reference path and SHA-256 in the run manifest and QC report.

## Immutable rules

- Keep the original 18-section Italian ABC Protocol unchanged.
- Use the fixed Golden Structural Reference by default. A later reference applies only when the user explicitly designates it as the structural replacement for that run.
- Treat current garment source files as identity authority.
- Preserve original files, previous references, branches, and releases.
- Never use a previous pilot dossier as garment identity evidence or as a fallback structural reference.
- Do not convert visible evidence into invented hidden facts.
- Mark unknown construction, fibres, measurements, tolerances, and fit data Proposed/TBC.
- Do not report Owner Review as factory approval.

## Release gate

A run is ready for Owner Review only after:

- all reference pages and source pages have been inspected;
- the active reference path and SHA-256 match the run manifest;
- every output PDF page has been rendered and visually checked;
- page count and dimensions have been verified;
- source photographs are retained unchanged;
- the manifest and QC report record hashes and limitations;
- ZIP integrity has been checked.

The phrase ABC-FINAL is reserved for work with all required physical and measurement evidence.
