# Agent instructions


## Owner-approved default visual dossier — v1.3.0 (2026-12-22)

This is the current default for ABC PROTOCOL START. It takes precedence over older conflicting guidance for the owner's visual dossier; the original Italian protocol remains unchanged and full 18-section / factory-ready compliance is a separate release class.

- Layout source: exact existing six-page A4 landscape Claramae PDF, re-confirmed by ABC_PROTOCOL_REFERENCE(7).pdf (Library ID libfile_62d189474c1c8191b97c4e7e0117166e; SHA-256 0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39). Do not alter it.
- Locked reusable four-view model: ABC_Agent_Provocateur_Vitoria_Dossier_4view illustrators(1).jpeg (Library ID libfile_c41ec9441c3c8191a7550b22a994a52b; [original image](https://chatgpt.com/library?file_id=libfile_c41ec9441c3c8191a7550b22a994a52b&account_id=personal); SHA-256 558c3e6c3ff9604394ca157f64271b7dc8be4f8135c725bbf4bd5e59963a0d42; 367635 bytes; 1536 x 1024 px). Retrieve and verify original bytes before every run. Reference is the exact four-view composite (front, true profile, three-quarter, back). Use it as the image-edit base, never a text-only regeneration. Preserve face, long wavy brown hair, skin tone, apparent height, body proportions/build, anatomy, each pose, view order, spacing, white background and clear platform footwear. Change only the garment; product source governs all new garment details. Never carry over Vitoria garment motifs or treat Vitoria briefs as part of a bra-only source; use clearly identified neutral coverage if necessary. Compare untouched regions and figure landmarks with the anchor; any material change fails model continuity QC. A generative edit is not guaranteed pixel-identical.
- One separate PDF per product, six required pages in exactly this order: (1) four-view locked-model illustration; (2) Design and Materials: detailed garment-only drawn front/back, genuinely separated component illustrations, enlarged details, coded swatches, colour/trim table and source/styling inset; (3) Workmanship and Decoration: annotated detail drawings, motif, edge, straps/hardware, closure and layer/section study, TBC where unseen; (4) Pattern and Assembly: garment-specific separated concept shapes, line legend, notches/directions, layer and closure studies, illustrated sequence, POM/fit fields TBC if absent; (5) Atelier Verification Register; (6) all original photographs. Extra pages only when needed/requested. No added standalone cover by default in this owner visual format.
- Absence of measured sizing or fit does not block the owner visual dossier. Mark unmeasured pieces NOT TO SCALE / PROPOSED TBC, and unseen construction UNKNOWN. Factory-ready claims or full Italian protocol compliance still require their distinct verification. Do not treat repeated photos, generic identical shapes, or text-only assembly as satisfactory technical illustrations.
- Before release, inspect every rendered page side by side with corresponding layout reference and check dense technical illustration, serif header, hierarchy, panels, source fidelity, typography, print legibility and native pixels. Check all four model views against the locked anchor and current source. Block if any required visual board, source fidelity, or model continuity gate fails. No claim of 600 DPI, editability, exact pixel preservation or production readiness without actual verification.

## Mandatory HD/HR gate — v1.3.0

The owner approved High Definition and High Resolution as an ongoing production requirement on 2026-12-22. Execute the canonical workflow in `SKILL.md` (Mandatory high-definition / high-resolution production workflow) and V09 in `QC_CHECKLIST.md`. 600 effective native PPI on both axes is the required raster print target; retain vector text and technical linework, original source photographs, the pinned master and locked model unchanged. Plan at the final placement size, verify actual native and embedded PPI and visual sharpness, and stop HD release on any unresolved required asset below target. A run-specific owner exception must disclose measured PPI; it never proves true native 600 DPI. No silent upscaling, substitution, rasterizing vector boards or false DPI claims. All existing source-evidence and concept-versus-factory-ready rules still apply.


## Scope

The executable ABC repository is the project root. Preserve existing files, branches, user changes, and locked artwork. Make changes only for the requested ABC phase.

## ABC Protocol

The authoritative Italian PDF is preserved at `protocol/source/ABC_Protocol_original.pdf`; its section mapping is `protocol/protocol_spec.json`. Treat the PDF as source material and keep all 18 sections. Do not invent details absent from the supplied garment evidence; use `OBSERVED`, `INFERRED / TBC`, `PROPOSED / TBC`, `UNSEEN / TBC`, or `LAB MUST CONFIRM`.

## Permanent authorities

- The final Golden Structural Reference is the exact-byte six-page Claramae PDF at `references/fixed/ABC_Claramae_6_Page_Structural_Reference.pdf` (SHA-256 `0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39`). It is the default layout, page-role, hierarchy, and information-density authority for every `ABC PROTOCOL START` run.
- Resolve the default through `references/manifest.json` and verify its path, SHA-256, six-page count, and A4-landscape dimensions before production. Stop if it is missing or altered; never silently fall back to an old dossier.
- An explicitly user-designated later structural reference may override the default for that run only. Merely attaching a garment source or an older dossier does not override it.
- Previous approved references, the 53-page corpus, and their visual contracts remain preserved on their existing branches and in Git history as supporting or historical evidence only. They cannot replace the fixed default.
- The current attached garment source is the identity authority.
- A previous pilot dossier is not a new garment source and must never be silently re-used as one.

## Production constraints

- Preserve original files and never overwrite locked artwork.
- Generated illustrations must remain separate from original source images.
- Verify source hashes, native pixels, effective PDF PPI, page dimensions and ZIP integrity.
- Do not claim visual fidelity, factory readiness, physical construction, exact fibre, measurements or approval without evidence.
- If the current source is missing or is only a previous dossier, stop before production and report the exact missing input.
- Keep dependencies minimal and run all available checks.

## Environment entrypoint

If the workspace is above this repository, use the repository directory as the working root. Confirm `AGENTS.md`, the protocol, `references/manifest.json`, the fixed Golden Structural Reference, any supporting visual corpus, and the intended current garment source before running `ABC PROTOCOL START`.
