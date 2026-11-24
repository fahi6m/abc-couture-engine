# ABC Protocol Runtime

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
