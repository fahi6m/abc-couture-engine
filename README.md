# ABC Couture Engine

A single, source-grounded ABC Couture production workflow for ChatGPT/Codex. The repository stores the protocol operating rules, reference-handling logic, quality gates, and release manifests. Private generated PDFs/ZIPs remain in the Work Library unless a release explicitly requires a GitHub binary artifact.

## Start a new ABC work run in Codex

1. Attach the current garment source photographs/PDF. The fixed six-page Golden Structural Reference in this repository is used automatically; attach another structural reference only when you explicitly want a run-specific override.
2. Tell Codex to use repository `fahi6m/abc-couture-engine`.
3. Say exactly: `ABC PROTOCOL START`.
4. Ask Codex to read `AGENTS.md`, `docs/CODEX_WORKFLOW.md`, the protocol source, and `references/manifest.json` before producing anything.
5. Require page-by-page visual inspection, source-grounded facts, editable outputs, and a written QC report.

Use this prompt:

```text
Use repository fahi6m/abc-couture-engine on main.
Read AGENTS.md, docs/CODEX_WORKFLOW.md, the original Italian ABC protocol, and references/manifest.json.
Use the fixed Golden Structural Reference by default. I have attached the current garment source files.
ABC PROTOCOL START.
Execute the actual couture production task. Preserve source identity, do not invent hidden construction, render and inspect every page, and commit the release manifest and QC record without deleting earlier work.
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

## Current release

The current corrected release is recorded in [docs/releases/vitoria-claramae-matched-2026-11-22.md](docs/releases/vitoria-claramae-matched-2026-11-22.md) and its machine-readable manifest is at [projects/vitoria_ap12928603690/manifest.json](projects/vitoria_ap12928603690/manifest.json).

Status: **OWNER REVIEW / CLARAMAE STRUCTURE MATCHED**. The release contains a six-page A4 landscape dossier, editable/vector support files, source photographs, and a QC record. Physical-sample-only details remain Proposed/TBC.

## Existing work is preserved

Earlier engine and experiment work remains in its existing branches, including:

- `abc-experimental-quality-gate-v1`
- `fix/abc-reference-golden-standard-20261120`
- `feat/abc-actual-dossier-assembler-20261121`
- `feat/dioni-work-review-packet-20261122`

The `main` branch is the stable instruction and release registry. No previous branch or source file was deleted.
