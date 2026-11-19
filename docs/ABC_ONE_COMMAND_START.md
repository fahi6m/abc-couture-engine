# ABC START — one-line input and execution

Use the existing \`fahi6m/abc-couture-engine\` at \`abc-experimental-quality-gate-v1\`. This entry is an additive implementation of the original Italian 18-section ABC Protocol, not a replacement engine or a changed protocol.

## Owner-facing command
Attach a PDF, PPTX, garment photographs, or a clearly grouped folder, then say **ABC START**. A text label may identify an existing queued Canva selection:

- \`ABC START\` with one PDF containing one or more product slides
- \`ABC START\` with one original PowerPoint presentation
- \`ABC START\` with a set of product photographs
- \`ABC START CANVA-DAG3UN1vDCU-P0007\`
- \`ABC START CANVA-DAG3sTYCwx4-P0005\`

The agent must locate the real attached file in its cloud workspace. Use \`python -m engine.abc_start --source "<actual attached path>" --output "outputs/<unique-run>"\`. When input is unambiguous in \`incoming/\` or \`uploads/\`, use \`python -m engine.abc_start --output "outputs/<unique-run>"\`. For queued Canva selections use \`--selection-id\`. Never infer the source bytes from merely knowing a Canva asset ID or a thumbnail URL; if only metadata is present, report the verified blocker and preserve the queue.

## Invariant rules
1. Read \`AGENTS.md\`, \`.agents/skills/abc-couture/SKILL.md\`, the unmodified \`protocol/source/ABC_Protocol_original.pdf\`, \`protocol/protocol_spec.json\`, the fixed PDF \`references/fixed/ABC_ARCHIVE_INPUT_5PAGE_REFERENCE.pdf\`, and \`config/artwork_locks.json\`.
2. Treat the permanent five-page PDF as a *FORMAT EXAMPLE*, never as the garment content for the current job. Treat the current attachment as the new garment input. Do not ask to attach the permanent example again.
3. Do not replace, merge, overwrite, or alter existing Canva designs; protect the selection queue and original images.
4. A multi-slide PPTX produces one independent look per actual slide. A multi-page PDF uses the existing product-identity parser to group looks, which must be checked for false splits/merges. For loose photos, one folder means one look; subfolders are separate looks. If grouping is ambiguous, preserve evidence and report ambiguity instead of inventing identity.
5. Preserve exact original media bytes and hashes. Canvas screenshots and compressed slide embeds are verifiable as *supplied source bytes*, not as original designer website masters.
6. Produce a genuine A3 source-backed review immediately when possible. This review is **NOT** the complete Protocol dossier. Its empty illustration, technical and pattern slots are blockers, never PASS.
7. To call a result *complete professional ABC dossier*, the agent must actually create and inspect front/true-side/three-quarter/back fashion illustration, garment-specific vector flats, conceptual pattern pieces, construction/detail diagrams, materials/evidence charts and all source pictures, then audit each of the 18 original sections against garment evidence. No missing tool can be converted to fake compliance.
8. Do not claim factory readiness without lab and measurements. Do not mark \`ABC-FINAL — APPROVED\` without user approval. Do not claim the engine is fully autonomous until a real supplied garment run has complete artwork and technical QC.

## Current capability
\`engine.abc_start\` handles actual PDF/PPTX/JPEG/PNG/WebP evidence ingestion and can assemble source-backed A3 review PDFs with hash-auditable source photos. It does **not** possess an autonomous image generation provider or full production-grade technical pattern renderer. A real professional final dossier needs those to be implemented and validated with actual garment-specific artwork. The agent must continue production when the necessary authorized visual generation tools are actually available, rather than substituting a scaffold.

## Durable selections
- D&G Dresses 2025 slide 7: \`CANVA-DAG3UN1vDCU-P0007\`
- Agent Provocateur Bikinis 2025 slide 5: \`CANVA-DAG3sTYCwx4-P0005\`

They must not be recreated or treated as source-media-complete until actual Canva image bytes are available through an authorized connection or an uploaded PPTX/PDF/media archive.

## Acceptance
Run the integration tests and inspect sample PDF pages before release. Deliver individual PDFs and a validation ZIP. Distinguish \`SOURCE_REVIEW_CREATED_NOT_FINAL\` from actual dossier completion.
