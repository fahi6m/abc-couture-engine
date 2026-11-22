# ABC Dioni workflow and reusable review packet

The Dioni Work pilot used the six supplied product image files as its garment
source. The original Italian 18-section protocol controlled the content; the
six-page Claramae PDF controlled page hierarchy; the 53-page corpus supplied
visual examples only. The Claramae sample is one different look, and its
construction, material names and measurements are never Dioni facts.

## What happened in the pilot

1. Verify the three authorities by SHA-256 and inspect the Claramae pages in
   order. Identify board roles: four views; design and materials; workmanship;
   pattern and assembly; atelier register; original photographs.
2. Preserve and hash the six Dioni photographs. The file whose name starts
   `apm0267340340` has a different product number and is treated as context,
   not proof of Dioni bra construction.
3. Create the garment-specific four-view candidate with the available visual
   generation tool, then compare its front, side, three-quarter and back with
   the source. It was one production action, not a reproducible autonomous
   image-generation API. Its motif and reverse remain interpretations.
4. Make front/back evidence boards from actual Dioni product photographs and
   enlarged, provenance-labelled crops. Export editable SVG traces of the
   *visible outer silhouette*, labelled explicitly **TRACE NOT PATTERN**.
   These are not measured cutting pieces.
5. Assemble the A3 landscape owner-review PDF, render every page, compare each
   page against the corresponding Claramae role, inspect source photographs,
   and record all 18 protocol sections. Where internal construction, exact
   materials or measurements cannot be observed, record TBC or BLOCKED.

The existing `engine.abc_start` performs evidence intake and
`engine.abc_assemble` assembles *supplied* genuine artwork, flats, construction
study, editable concept SVGs, registers and original photographs. Neither
module generates an illustration or certifies it automatically. The new
`engine.abc_review_packet` creates a reproducible page-by-page inspection
surface for a completed candidate dossier. Each comparison PNG pairs the
actual A3 page with its pinned Claramae structural page. The cover has no
structural counterpart; supplementary original-photo pages pair with
Claramae page 6. The JSON and Markdown reports record source hashes and the
18 Italian section titles. Every section starts **pending evidence review**.

## Run against the starter kit and a Dioni candidate

After producing a dossier with the existing assembler, point the review
packet at the **actual** files. The paths below assume the unmodified starter
kit was extracted into `kit/` alongside the repository:

```bash
python -m engine.abc_review_packet \
  --dossier /path/to/actual/ABC_DIONI_A3_CANDIDATE_REVIEW.pdf \
  --reference kit/02_PERMANENT_REFERENCES/ABC_Claramae_6_Page_Structural_Reference.pdf \
  --protocol kit/02_PERMANENT_REFERENCES/ABC_Protocol_Original_Italian_18_Sections.pdf \
  --corpus-part kit/02_PERMANENT_REFERENCES/ABC_Visual_Corpus_Part_1_Pages_01-28.pdf \
  --corpus-part kit/02_PERMANENT_REFERENCES/ABC_Visual_Corpus_Part_2_Pages_29-53.pdf \
  --protocol-spec protocol/protocol_spec.json \
  --source-dir kit/03_OPTIONAL_TEST_GARMENT_DIONI/source_images \
  --output outputs/dioni-review-unique-run
```

All permanent reference hashes and page counts are pinned in the code. Inputs
are read only; the output directory must be new or empty. The output contains
`review_report.json`, `review_report.md` and one `page_comparisons/*.png` per
dossier page. The comparison images are for the owner and atelier to inspect,
not computer-certified visual matches. Nothing is marked ABC-FINAL or factory
ready without the missing physical evidence and explicit review.

The original photographs and candidate visual work are not bundled into this
source-code change. Supply authorized artwork and source files to the engine
for each garment; retain their original bytes separately from generated work.
