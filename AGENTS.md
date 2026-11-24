# Agent instructions

## Scope

The executable ABC repository is the project root. Preserve existing files, branches, user changes, and locked artwork. Make changes only for the requested ABC phase.

## ABC Protocol

The authoritative Italian PDF is preserved at `protocol/source/ABC_Protocol_original.pdf`; its section mapping is `protocol/protocol_spec.json`. Treat the PDF as source material and keep all 18 sections. Do not invent details absent from the supplied garment evidence; use `OBSERVED`, `INFERRED / TBC`, `PROPOSED / TBC`, `UNSEEN / TBC`, or `LAB MUST CONFIRM`.

## Permanent authorities

- The fixed six-page Claramae PDF at `references/approved/ABC_AP01_Claramae_Original_6_Page_A4_Reference.pdf` is the layout and board authority.
- The 53-page corpus and visual contract at `references/approved/` are supporting visual evidence only.
- The current attached garment source is the identity authority.
- A previous pilot dossier is not a new garment source and must never be silently re-used as one.

## Production constraints

- Preserve original files and never overwrite locked artwork.
- Generated illustrations must remain separate from original source images.
- Verify source hashes, native pixels, effective PDF PPI, page dimensions and ZIP integrity.
- Do not claim visual fidelity, factory readiness, physical construction, exact fibre, measurements or approval without evidence.
- If the current source is missing or is only a previous dossier, stop before production and report the exact missing input.
- Keep dependencies minimal and run all available checks.

## Environment entrypoint

If the workspace is above this repository, use the repository directory as the working root. Confirm `AGENTS.md`, the protocol, the pinned reference, the visual corpus and the intended engine source before running `ABC PROTOCOL START`.
