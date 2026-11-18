# AP-01 drawing pipeline repair v001

Status: **EXPERIMENTAL / REVIEW ONLY**

## Root cause of the failed technical review

The prior technical-sheet builder encoded the garment as a handful of primitive ReportLab calls: circles for cups, rectangles/trapezoids for bands, straight lines for straps and generic rectangles for detail panels. It had no reusable contour model, no component path registry, no lace/embroidery texture layer, no stitch-path semantics and no vector source asset output. Consequently, it could not express asymmetric cup contours, underwire channels, scalloped lace, bridge/wing relationships or hardware detail.

## Repair implemented

`vector_reconstruction.py` now maintains explicit source-driven component geometry using cubic Bézier paths and layered paths. It emits editable `vector/front_flat.svg` and `vector/back_flat.svg` assets plus a five-page review PDF containing:

- detailed front/back flats with curved cup, bridge, band, strap and closure relationships;
- separate stitch-map sheet with dashed stitch/reference paths and underwire/channel callouts;
- component-linked fabric, trim and hardware sheet;
- swatch, stitch-sample, hook/eye and TBC dimension register;
- side-by-side comparison of the former primitive icon language and the repaired vector language.

The Claramae photographs remain the product-specific source of truth. The linework is not copied from another bra pack. Unverified geometry and dimensions are labelled PROPOSED / TBC or LAB MUST CONFIRM.

## Visual comparison result

The repaired side uses non-circular cup contours, scalloped heart-lace repeats, curved band geometry, layered cup/ruffle construction and repeated stitch paths. It is demonstrably more garment-specific than the previous primitive review. Direct side-by-side comparison against the newly described professional benchmark remains BLOCKED because the benchmark image and six design boards are not present as local attachments in this environment.

Remaining capability gap: no automated vectorization or garment-CAD tracing from raster photographs. These authored paths are an engineering improvement, not verified production patterns.
