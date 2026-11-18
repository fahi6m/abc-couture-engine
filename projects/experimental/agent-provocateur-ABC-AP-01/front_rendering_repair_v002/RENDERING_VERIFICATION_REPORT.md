# Claramae front rendering repair v002

**Rendering result: PASS in the two independent PDF engines tested. Garment accuracy: PARTIAL; approval remains withheld.**

## Diagnosis and scope

The existing v001 SVG contains visible artwork, and its PNG contains the same front reconstruction. Inkscape independently rendered the SVG successfully. The local v001 comparison PDF also rendered the right-hand drawing in Poppler and Ghostscript. The reported blank panel and image decompression error could not be reproduced from those local bytes; their exact external cause therefore remains unconfirmed. A renderer/version or a differently recovered/downloaded file could matter, but neither is established by this investigation.

The old export used MuPDF SVG conversion, a nested imported PDF Form XObject for the drawing and ReportLab's chained `/ASCII85Decode /FlateDecode` filter for the photograph. These were valid in the local engines tested; their presence alone is not evidence of corruption. The prior file-open checks did not establish external-viewer compatibility.

The new pipeline exports the entire comparison layout in one Inkscape 1.4 / Cairo PDF operation. It removes the ReportLab-to-MuPDF page-grafting step and uses a single `/FlateDecode` image stream. Fonts are embedded. Both photograph and drawing use equal 540-point-wide boxes with the source aspect ratio preserved. The editable drawing SVG is copied exactly from v001; its SHA-256 is unchanged. The PNG is rendered directly from that SVG through Inkscape.

## Actual exported-file verification

| Check | Result and evidence |
|---|---|
| Editable SVG visible | PASS. Inspected independently with Inkscape. 525 path elements; no embedded raster artwork. |
| PNG visible | PASS. 3264 × 2736 pixels, white background; complete straps, three bows, cups, seams, cradle, lace, ruffle and band. |
| Poppler 26.05.0 PDF render | PASS. `PDF_RENDER_POPPLER.png`, 2382 × 1684 pixels, 144 DPI. Render log empty; complete right panel visually inspected. |
| Ghostscript 10.05.1 PDF render | PASS. `PDF_RENDER_GHOSTSCRIPT.png`, 2381 × 1684 pixels, 144 DPI. No decompression or PDF rendering errors reported; complete right panel visually inspected. |
| SVG/PNG/PDF consistency | PASS for geometry and displayed feature inventory. PDF-panel versus direct-SVG PNG mean absolute RGB difference: 2.8491/255 (Poppler), 4.1887/255 (Ghostscript), after scaling the same panel bounds. Antialiasing and texture rendering differ slightly. |
| Blank/missing regions | PASS in tested renders. Both straps, outer bows, cup seams/channels, centre gore/bow, lace/ruffle and lower band contain nonwhite drawing content. Numeric region checks supplement visual inspection; they do not certify fashion accuracy. |
| Clipping and layout | PASS. Complete silhouette visible in both renders; no selectable text outside page boundaries. One A3 landscape page. |
| Vector preservation | PASS. 523 PDF drawing-path objects. Only one raster image: the original product photograph. |
| Embedded image decode | PASS. Decoded RGB pixels exactly equal the original 408 × 342 product photograph. Filter is `/FlateDecode` only. |
| Preservation | PASS. All files in front accuracy gate v001, AGENTS.md and SKILL.md retain their baseline hashes. No new garment view or dossier. |

The PNG is a high-resolution vector render; it does not add evidence to the original 408 × 342 photograph. The source photograph is enlarged to about 54.4 effective PPI for inspection. The SVG hash is `511d80b58f17eed60d8f5ed14e4faeca3884a63dac997738a651b08f5ad4436b`; PDF hash is `b711c237f66c41476f6363248f60d4cedf1db4719ed991ff2f7236acc7c148a3`.

## Garment-accuracy limitations, separate from export

The original reconstruction remains unchanged. Its lace filigree, mesh hatch, gathered folds, picot repeat and minor contours are approximations rather than verified thread-level reconstruction. The opaque grey centre-gore appearance and regularity of some trim differ from the photograph. Hidden seams, textile composition, stitch specifications, all measurements and factory flattening remain PROPOSED / TBC or LAB MUST CONFIRM. This repair establishes visible, consistent export in the tested engines; it does not grant garment-fidelity approval or production readiness.

The scripts and renderer logs are included for reproduction. Inkscape emitted GTK/Pango initialization warnings during PDF export; it exited successfully, fonts embedded, and both independent renders completed. Other untested PDF viewers are not certified by these checks.
