# Bordelle SS27B14RA owner review

Source: the owner's one-page `Bordelle - Bras - 5no.pdf`. The eight embedded
600 × 900 JPEG streams are preserved byte-for-byte in `source/`; hashes are in
`output/SOURCE_MANIFEST.json`. The Italian 18-section protocol governs content.
The pinned six-page Claramae PDF is the sole visual/layout comparison.

`build.py` creates a seven-page A3 landscape **review** dossier. The first page
is a source register; pages 2–7 are paired with Claramae pages 1–6 by
`verify.py` and the repository's `engine.abc_review_packet`. The Page 3 SVG
contains editable paths and text; embedded source photographs remain raster.
The 300/600 DPI proofs are page rasterizations, not new source detail.

## Visual decision: PARTIAL, not approved

- Page 2 has four source photograph angles, but no approved four-view couture
  drawing. Matching suspender/brief styling is not part of the bra.
- Page 3 has source-specific exterior vector studies, but their mesh texture,
  edge construction and hardware detail are below the reference's fidelity.
  Hidden geometry and physical pattern pieces are unverified.
- Page 4 enlarges actual source crops; close detail reaches only about 89
  effective PPI at print size. It cannot support a 300 PPI construction claim.
- Page 5 is marked concept only: no cut-ready graded pattern, seams, notches,
  stretch orientation or fit data exist in the supplied slide.
- Colour and composition are marked TBC where the source lacks measurements,
  supplier swatches or specifications. All 18 protocol sections remain pending
  evidence review in `output/VISUAL_QC.json`.

The formal report and all seven comparison images are in
`output/formal_review/`. The document is **not factory ready** and does not
claim visual parity with the reference.

## Rebuild

From the repository root:

```bash
python projects/bordelle_ss27b14ra/build.py
python projects/bordelle_ss27b14ra/verify.py
```

The review ZIP includes the source PDF, original JPEGs, dossier, SVG, proofs,
comparisons and checks. `intake/` is the standard engine source-review result.
