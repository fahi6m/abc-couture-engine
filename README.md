# ABC Couture Engine

A single, source-grounded ABC Couture production workflow for ChatGPT/Codex. The stable `main` branch contains the operating instructions, reference manifest, quality gates and release registry. **Current workflow specification: v1.3.0 (2026-12-22).** It is not a guarantee of an independently runnable renderer or a factory-ready production system. Private source assets and generated deliverables must stay in authorized storage.

## Start a new ABC work run in Codex

1. Attach the current garment source photographs/PDF. The fixed six-page Golden Structural Reference in this repository is used automatically; attach another structural reference only when you explicitly want a run-specific override.
2. Tell Codex to use repository `fahi6m/abc-couture-engine`.
3. Say exactly: `ABC PROTOCOL START`.
4. Ask Codex to read [AGENTS.md](AGENTS.md), [SKILL.md](SKILL.md), [PAGE_MAP.md](PAGE_MAP.md), [QC_CHECKLIST.md](QC_CHECKLIST.md), [docs/CODEX_WORKFLOW.md](docs/CODEX_WORKFLOW.md), and [references/manifest.json](references/manifest.json) before production. Resolve and verify the authorized original protocol source and fixed model anchor; stop if required sources are unavailable.
5. Require page-by-page visual inspection, source-grounded facts, editable outputs, and a written QC report.

Use this prompt:

```text
Use repository fahi6m/abc-couture-engine on main.
Read AGENTS.md, SKILL.md, PAGE_MAP.md, QC_CHECKLIST.md, docs/CODEX_WORKFLOW.md and references/manifest.json.
Verify the authorized original Italian protocol, fixed Golden Structural Reference and locked four-view model before production. I have attached the current garment source files.
ABC PROTOCOL START.
Execute the actual couture production task. Preserve source identity, do not invent hidden construction, render and inspect every page, and apply the v1.3.0 native resolution gate. Record the release manifest and QC without exposing private materials or deleting earlier work.
```

## Authority order

1. The original 18-section Italian ABC Protocol is immutable.
2. The fixed exact-byte PDF at `references/fixed/ABC_Claramae_6_Page_Structural_Reference.pdf` is the default layout and information-density authority for every run. Its SHA-256 is pinned in `references/manifest.json`.
3. The attached garment source photographs/PDF are the identity authority.
4. The 53-page visual corpus is supporting visual evidence only; it cannot override the current garment source.
5. Unknown physical facts must be labelled Proposed/TBC, never presented as verified.

An explicitly user-designated later structural reference may override item 2 for one run only. A prior dossier never does so implicitly.

## Quality labels

- **Verified** — directly visible in the supplied source or checked in the rendered output.
- **Proposed/TBC** — a reasonable technical proposal where the source does not expose construction, fibre, measurements, tolerances, or a physical sample.
- **Owner Review** — structurally complete and visually checked against the reference, but not a factory approval.
- **ABC-FINAL / factory-ready** — use only when every required physical and measurement input has actually been verified.

## Current workflow and validation

- **Visual format:** one six-page A4 landscape dossier per product, matching the pinned Claramae structure, with the locked four-view model; garment-only replacement and source fidelity are required.
- **HD/HR:** target 600 effective native PPI on both axes for required raster assets; preserve vector text/linework and original photographs. Upscaling is not native detail. Disclose measured PPI and block an HD claim if the requirement fails unless an explicitly authorized exception is recorded.
- **Factory-ready:** a separate release class requiring actual physical and measurement verification; missing measurements and construction facts remain Proposed/TBC.
- **Source availability:** the original protocol PDF and section specification are referenced by `AGENTS.md` but the paths `protocol/source/ABC_Protocol_original.pdf` and `protocol/protocol_spec.json` are currently absent from `main`. Obtain authorized copies and verify their integrity before claiming full protocol compliance. Do not publish private source files merely to resolve these paths.
- See [CHANGELOG.md](CHANGELOG.md) for version history and regression scope. The workflow specification is current; this does not certify a new garment or independent execution test.

## Historical corrected release

The earlier corrected release is recorded in [docs/releases/vitoria-claramae-matched-2026-11-22.md](docs/releases/vitoria-claramae-matched-2026-11-22.md) and its machine-readable manifest is at [projects/vitoria_ap12928603690/manifest.json](projects/vitoria_ap12928603690/manifest.json).

Status: **OWNER REVIEW / CLARAMAE STRUCTURE MATCHED**. The release contains a six-page A4 landscape dossier, editable/vector support files, source photographs, and a QC record. Physical-sample-only details remain Proposed/TBC.

## Existing work is preserved

Earlier engine and experiment work remains in its existing branches, including:

- `abc-experimental-quality-gate-v1`
- `fix/abc-reference-golden-standard-20261120`
- `feat/abc-actual-dossier-assembler-20261121`
- `feat/dioni-work-review-packet-20261122`

The `main` branch is the stable instruction and release registry. No previous branch or source file was deleted.

## Public repository hygiene

Public visibility does not grant a license to reuse third-party photos, designs, or private work. Keep sensitive credentials, private reference materials, and unauthorized binary artifacts out of commits, including history. Review access and permissions before publishing any additional assets.
