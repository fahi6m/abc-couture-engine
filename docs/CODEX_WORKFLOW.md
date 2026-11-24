# Codex ABC Work Workflow

This document is the operating guide for using `fahi6m/abc-couture-engine` through ChatGPT/Codex.

## 1. Start from the current source package

For every new garment, attach:

- the garment source photographs or the official product PDF;
- any optional close-ups, physical-sample photographs, measurements, or trim references.

The default layout authority is `references/fixed/ABC_Claramae_6_Page_Structural_Reference.pdf`, resolved and hash-checked through `references/manifest.json`. A different structural PDF applies only when the user explicitly designates it as a run-specific override. A previous dossier is never a substitute for either the fixed reference or the current garment source.

## 2. Run command

In ChatGPT/Codex, identify the repository and send:

```text
Use repository fahi6m/abc-couture-engine on main.
Read AGENTS.md, docs/CODEX_WORKFLOW.md, the original Italian ABC protocol,
and references/manifest.json. Use the fixed Golden Structural Reference by default.
ABC PROTOCOL START.
Execute the actual couture production task, not a planning exercise.
```

Codex must read the repository instructions before editing. It must verify the fixed reference's path, SHA-256, byte size, page count, and A4-landscape dimensions before production. If the user explicitly designates a new structural reference, it supersedes the fixed layout reference for that job only; the original 18-section Italian protocol remains unchanged.

## 3. Required analysis before drawing

Codex must:

1. inspect every page of the reference PDF at readable resolution;
2. record page size, orientation, page role, panel hierarchy, typography scale, labels, image density, and technical-board conventions;
3. inspect every supplied garment source image/PDF page;
4. separate visible facts from inferred or hidden facts;
5. create a project manifest with source hashes, reference hash, product identity, and status.

If the fixed reference is missing or fails manifest verification, stop and report the mismatch. Do not fall back to an old pilot or dossier.

The source garment controls identity. The reference controls structure and information density. The visual corpus is evidence for presentation language, not evidence for unobserved garment details.

## 4. Production scope

A genuine garment-specific run should include, as source evidence permits:

- a four-view fashion/technical illustration set;
- front/back flats and editable vector/technical files;
- design, material, colour, trim, and workmanship registers;
- construction and detail studies;
- concept pattern pieces and a pattern/assembly board;
- layer section, closure integration, points of measure, and fit/QC tables;
- original source photographs kept unchanged;
- a professionally assembled A3 landscape dossier when the brief requires A3, or the exact supplied reference page size when it requires that;
- a machine-readable manifest and a human-readable QC report.

If a physical sample or measurement chart is absent, the relevant pattern, fibre, tolerance, and fit values must be marked Proposed/TBC. Do not fabricate them and do not call them factory verified.

## 5. Illustration safety and source separation

If an image-generation step is blocked, use a garment-only technical prompt or an editable vector fallback. Exclude model identity and unnecessary body detail. Never relabel an untouched source photograph as an illustration, and never replace a garment-specific result with a generic fashion image.

## 6. Visual quality gate

Before reporting completion, Codex must:

- render every PDF page to an image;
- inspect the rendered pages, not only the source layout;
- compare each page with the supplied reference page role;
- check that labels, linework, tables, swatches, and source images are legible;
- verify PDF page count, dimensions, and ZIP integrity;
- record findings in `QUALITY_CONTROL.md` and `QUALITY_CONTROL.json`;
- distinguish Owner Review from factory-ready approval.

## 7. GitHub update procedure

For a material project update:

1. read the current `main` branch and relevant feature branches;
2. preserve existing files and history;
3. use a work branch such as `work/<project>-YYYYMMDD` for large implementation changes;
4. commit the source-grounded manifest, workflow documentation, QC report, and release notes;
5. verify the resulting commit and file contents;
6. merge to `main` only when the release registry is coherent.

The stable `main` branch may contain text manifests and instructions while private high-resolution PDFs/ZIPs remain in the Work Library. Never claim that a binary is in GitHub unless its path and commit have been verified.

## 8. Safe language

Use:

- `Verified` for facts visible in the supplied source or checked in the rendered output;
- `Proposed/TBC` for hidden construction, exact fibre, measurements, tolerances, or other unobserved facts;
- `Owner Review` for a structurally complete, source-grounded dossier awaiting physical validation;
- `ABC-FINAL` only after all required evidence has been checked.

Never claim a physical sample, exact fibre, Pantone value, production tolerance, or approval that was not supplied or verified.
