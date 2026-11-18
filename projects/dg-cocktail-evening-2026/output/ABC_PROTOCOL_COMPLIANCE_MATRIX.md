# ABC Protocol compliance matrix — revised pilot

Source: original Italian ABC Protocol, sections 1–18. Pilot: F623MTILME4N0000.
Structural PDF validity does not imply visual or technical approval.

| § | Source requirement / checkpoint | Status | PDF page / evidence | Exact corrective action |
|---:|---|---|---|---|
| 1 | One look; correct garment type and source order | PARTIAL | PDF p1; source PDF p3 | Add other looks only on explicit batch instruction. |
| 2 | Cover plus four plates; supplementary space | PASS | PDF pp1-8 | Retain eight-page layout. |
| 3 | Plate order, numbering and clickable index | PASS | PDF pp1-8; seven index links | Recheck links after layout changes. |
| 4 | Recognizable original visual cover and counts | PASS | PDF p1; product_front.jpeg | Retain original image provenance. |
| 5 | Four complete couture views on one page | PARTIAL | PDF p2; generated 1536x1024 asset | Verify anatomy/garment fidelity with real side view; improve native PPI. |
| 5 | Same adult model, true profile, complete figures and four view labels | PARTIAL | PDF p2; visual inspection | Confirm exact consistency with independent view comparison. |
| 6 | Flats, separate pattern pieces and cut/sew data | PARTIAL | PDF pp3,6 | Atelier to confirm true pieces, grain, seams, notches and allowances. |
| 6 | Distinct cutting/stitch lines, notches, matching edges and grain | PARTIAL | PDF p6; all labelled TBC | Draft from measured sample; obtain atelier approval. |
| 6 | Drape, fabric enlargement and original front thumbnail | PARTIAL | PDF pp3,6 | Add verified drape construction and enlarged source detail. |
| 7 | Enlarged construction, zip, assembly and accessories | PARTIAL | PDF p4 | Confirm hidden zip/hem/sequin attachment; add evidenced accessory details. |
| 7 | Seams, hem, sequin application, zip components and attachment | PARTIAL | PDF p4 vector callouts | Inspect garment internals and draw verified sectional details. |
| 7 | Numbered assembly and sample inspection points | PARTIAL | PDF p4 proposed sequence | Confirm actual order and test operations in atelier. |
| 8 | All six original photographs | PASS | PDF pp5,8; six unique reference images | Preserve original extracted bytes. |
| 8 | Reference image identity, labeling and unaltered bytes | PASS | PDF pp5,8; REVISED_ASSET_PROVENANCE.json | Preserve source files and source-page mapping. |
| 9 | Additional pages for legibility | PASS | PDF pp6-8 | Add further pages if confirmed detail expands. |
| 10 | Original-garment fidelity | PARTIAL | PDF pp2-5 vs source p3 | Compare against new true-side and close garment references. |
| 10 | Silhouette, neckline, length, volume and drape fidelity | PARTIAL | PDF pp2,3 vs original page 3 | Compare with full side reference and physical sample. |
| 11 | Ink/Copic-style adult model, consistent figure | PARTIAL | PDF p2; visual review | Obtain style approval; native resolution below 300 PPI. |
| 11 | Fine ink and Copic-style rendering on white | PARTIAL | PDF p2; account-level generated image | Obtain approved ABC style comparison; increase native resolution. |
| 12 | Transparency and coverage layers | BLOCKED | Source p3 does not reveal inner layers | Inspect garment and confirm lining/coverage. |
| 13 | Distinct material and surface detail studies | PARTIAL | PDF pp4,7,8 | Lab confirm base textile, sequin composition and attachment. |
| 13 | Sequin distribution, surface and attachment evidence | PARTIAL | PDF pp4,7,8 | Source supports sparkle only; lab confirm attachment and base. |
| 14 | Platform footwear and separate accessory studies | PARTIAL | PDF p2 labels proposed platforms | Create separate accessory drawings from stronger references. |
| 14 | Pole-dance platforms labelled ADDED STYLING / PROPOSED | PASS | PDF p2 | Retain styling label; accessories still need separate studies. |
| 15 | Complete coded fabric/trim/colour register | PARTIAL | PDF p7, F01/F02/T01/T02 | Physical swatch, lab composition, complete physical specs. |
| 15 | Codes, locations, texture, colour and sources | PARTIAL | PDF p7 | Add physical swatches and confirmed material structure. |
| 15 | Fibre %, Pantone system, weight, stretch and recovery | BLOCKED | PDF p7, all TBC | Lab/supplier confirmation and measured swatches required. |
| 16 | Evidence labels, measurements and sample QC | PARTIAL | PDF pp3,4,6,7 | Atelier measurements and fitting required. |
| 17 | Native resolution, layout and aspect ratio | PARTIAL | HIGH_DEFINITION_AUDIT.json | Replace low-PPI native assets; embed custom fonts if required. |
| 17 | 300 effective PPI where native source permits | PARTIAL | HIGH_DEFINITION_AUDIT.json | Obtain higher native sources and tool output; no upscaling. |
| 17 | White landscape pages, margins, vector lines and legible labels | PASS | PDF pp1-8; visual inspection | Reinspect after any content change. |
| 18 | Final visual and technical delivery QC | PARTIAL | PDF pp1-8; QC reports | Close fidelity, technical and HD gates before final approval. |
| 18 | Index links, page count and source photos | PASS | PDF p1 links; pp5,8 photos | Revalidate after export. |
| 18 | Four-view fidelity, technical completeness and final approval | BLOCKED | VISUAL_FIDELITY_REPORT.md | Close open evidence and HD gates before approval. |

Additional gates: each original image is byte-preserved in the reference folder;
native raster placement and effective PPI are recorded in HIGH_DEFINITION_AUDIT.json.
Cutting, seam allowances, lining, fibre composition, Pantone and hidden zip details are TBC.
