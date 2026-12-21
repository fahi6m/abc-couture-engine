# ABC Couture reference skill changelog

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
