# ABC Couture reference skill changelog

## 1.3.0 — 2026-12-22 — owner-approved HD / HR quality gate

Owner requested that High Definition and High Resolution be preserved in the saved workflow after BO-01 Neda. Added mandatory 600 effective native PPI print target, per-placement native/embedded PPI calculation, original preservation, vector-first technical details, print-size/zoom inspection, and explicit blocked/exception procedure. The master PDF, locked model and prior output files were not edited. The page-role map remains unchanged. Version 1.2.0 accepted owner visual layout is retained; the new HD gate applies prospectively. This is a production requirement, not a promise that a particular generator can create high-resolution artwork.

**Regression / validation:** exact pinned master and model manifest fields preserved. Existing accepted layout retains six A4 landscape pages. Numeric gate checks executed using the standard formula, with historical BO-01 four-view source dimension (1536 × 1024) and placement (708 × 472 pt) from the prior production run; it correctly fails the new standard rather than being relabeled. Earlier BO-01 QC reports generated technical art 1492 × 1054 and source photographs 496 × 702 / 600 × 900; original preservation remains required. These are run records, not a fresh visual or physical revalidation of the archived PDF. No new garment generated in this change.

| Regression case | Native pixels | Native PPI X / Y | Expected result |
| --- | --- | --- | --- |
| A4 full-page | 7016 × 4961 | 600.02 / 600.04 | PASS |
| A3 full-page | 9922 × 7016 | 600.04 / 600.02 | PASS |
| Neda prior four-view actual placement | 1536 × 1024 | 156.20 / 156.20 | FAIL (expected) |
| Native half-width 1200px at 2 inches | 1200 × 1200 | 600.00 / 600.00 | PASS |
| Upscaled 600 native to 1200 embedded at 2 inches | 600 × 600 | 300.00 / 300.00 | FAIL (expected) |


## 1.2.0 — 2026-12-22 — owner-approved fixed layout and model

Owner confirmed the same six-page structural PDF and supplied the Vitoria four-view illustration as the locked adult-model visual anchor. Verified exact six-page A4 landscape PDF hash, anchor SHA-256, 367635-byte size, and 1536 x 1024 pixels. Both originals are retained in the Library and recoverable by the pinned IDs. The PDF hash equals the existing fixed default. The owner explicitly requests separate six-page visual dossiers without measurements/fit as prerequisites. New model/visual checks reject model drift, generic patterns, repeated photos instead of drawn components, and sparse text-only assembly. Full Italian protocol/factory-ready compliance is distinct. Prior five-product reviews failed visual fidelity and are not accepted regression outputs. Reference integrity and configuration validated; future generated garment outputs still require individual visual QC. No generated output acceptance inferred from this change.


## 1.1.0 — 2026-12-22 — original 18-section protocol reconciliation

**User input:** `ABC_18_SECTION_COMPLIANCE.json` (Library ID `libfile_530af454d4208191ac446a11a797764e`; SHA-256 `533a34d023b3b9cbc50c56ec729c0df36a7f4cbe566c6f9125c5beb3303d610e`). This is a historical compliance report, not the protocol prompt. It contains 7 PASS and 11 PARTIAL verdicts for a prior bra dossier; no verdict is transferred to future runs.

**Source verified:** the JSON's `source_protocol_sha256` exactly matches `ABC - Protocol .pdf` in Library ID `libfile_4de6d97c1d7c8191bf0eb7a5a96d5e9a`, 355,659 bytes, SHA-256 `ecfa09248b1a90356d8e48c1c1e93df8cfd6ea2bff700806e98663c4af28d9f4`, 12 A4 portrait pages with 18 sections. The named repo source path remains missing on main; the original Library file is preserved unchanged.

**Correction:** the 53-page visual corpus's 5/6-page product blocks omit a separate general cover, while protocol §§2–4 (PDF pp. 1–3) require 1 cover + ≥4 boards per look. Updated SKILL/PAGE_MAP/QC to require protocol order, cover, full four-view and extra pages for information density; preserve the six-page fixed reference unchanged. A complete six-role example plus cover ordinarily requires ≥7 output pages for one look. No new garment dossier has been made.

**New gate:** an 18-row section ledger with source page, output page/object, garment evidence, PASS/PARTIAL/FAIL/UNKNOWN, reason and repair. Generic “see PDF and editable files” is not adequate proof. The exact source status must be checked anew for each garment. Pinned source and user reference are recoverable without re-upload, subject to Library access and hash verification.

**Validation:** parsed JSON and counted statuses; hashed the local protocol PDF and matched the JSON's source hash; reviewed sections 1–18 and their PDF page positions; checked that all four documentation files retain distinct protocol/reference roles. No physical sample, editable dossier or new-garment regression run was supplied; production acceptance is not asserted.

## 1.0.0 — 2026-12-22 — reference mapping, not a changed runtime default

**Authorized scope:** user explicitly selected the recovered 53-page PDF for first-run master analysis and requested a reusable skill package in the existing ABC project. No garment production was authorized. The six-page Claramae default, `references/manifest.json`, original source PDF, existing release files and branches remain unchanged.

**Source pin:** `ABC_Agent_Provocateur_10_Products_PARTIAL.pdf`; Library ID `libfile_745db26a30488191944fda9861c72fc5`; backing ID `file_00000000dfe08210b8961babefab2835`; 41,940,658 bytes; SHA-256 `30fdc7d0b102bc9a574cd1660311db867168db267970b7b987b808476928cdfb`; 53 A3 landscape pages, 1190.55 × 841.89 pt. Persistent source: https://chatgpt.com/library?file_id=libfile_745db26a30488191944fda9861c72fc5&account_id=personal

**Added:** `SKILL.md`, `PAGE_MAP.md`, `QC_CHECKLIST.md`, `CHANGELOG.md` in the existing repository. PAGE_MAP covers physical pages 1–53 individually and distinguishes explicit PDF labels from observed patterns; QC requires role/page, evidence, export/editability and factory-readiness checks. These documents do not constitute an installed personal skill or a new production engine.

**Validation:** source opened with Poppler/PyMuPDF, exact SHA-256 and dimensions computed; 53 pages rendered at readable inspection size and reviewed in nine sequential contact sheets alongside extracted text; selected technical pages checked for embedded image size/effective PPI. All 53 map entries account for a unique physical page. Saved repository files must be fetched back after write and their contents checked before claiming persistence.

**Findings / unresolved items:**

1. The corpus is explicitly `PARTIAL`: seven five-page sets lack at least one normal board; AP-02, AP-06 through AP-10 omit fashion views, and AP-04 omits design/material. AP-08 p. 41 is a limited cutting study despite p. 42 reporting the generated pattern study unavailable. Do not mimic these omissions as a standard.
2. Widespread raster board art measures about 97–106 effective PPI (e.g. pp. 1–4, 9, 51). Exact 600-DPI and editable-vector delivery cannot be inferred. Retype/redraw natively and test export when required.
3. Source-photo pages claim originals are unchanged, but the upstream original bytes were not supplied to this analysis. Do not mark their fidelity independently verified.
4. The Italian 18-section protocol and its spec are mentioned in repository AGENTS.md but absent from the verified main tree. Find and verify their authoritative location before asserting full protocol compliance.
5. The 53-page A3 corpus conflicts in size/scope with the pinned six-page A4 Claramae runtime default. The current request authorizes analysis of the former; a future garment run must explicitly select its active structural authority under existing repository rules. No manifest/default change was made.

**Regression:** documentation-only mapping checked against the six-page role order declared in `references/manifest.json`; no accepted output regenerated and no garment run performed. A future reusable change must be proposed to the user, approved, versioned and compared with approved reference and accepted dossiers before activation.
