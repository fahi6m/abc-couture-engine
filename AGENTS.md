# Agent instructions

## Scope

The executable ABC repository is the project root. Preserve existing files, branches, user changes, and locked artwork. Make changes only for the requested ABC phase.

## ABC Protocol

The authoritative Italian PDF is preserved at `protocol/source/ABC_Protocol_original.pdf`; its section mapping is `protocol/protocol_spec.json`. Treat the PDF as source material and keep all 18 sections. Do not invent details absent from the supplied garment evidence; use `OBSERVED`, `INFERRED / TBC`, `PROPOSED / TBC`, `UNSEEN / TBC`, or `LAB MUST CONFIRM`.

## Permanent authorities

- The final Golden Structural Reference is the exact-byte six-page Claramae PDF at `references/fixed/ABC_Claramae_6_Page_Structural_Reference.pdf` (SHA-256 `0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39`). It is the default layout, page-role, hierarchy, and information-density authority for every `ABC PROTOCOL START` run.
- Resolve the default through `references/manifest.json` and verify its path, SHA-256, six-page count, and A4-landscape dimensions before production. Stop if it is missing or altered; never silently fall back to an old dossier.
- An explicitly user-designated later structural reference may override the default for that run only. Merely attaching a garment source or an older dossier does not override it.
- Previous approved references, the 53-page corpus, and their visual contracts remain preserved on their existing branches and in Git history as supporting or historical evidence only. They cannot replace the fixed default.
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

If the workspace is above this repository, use the repository directory as the working root. Confirm `AGENTS.md`, the protocol, `references/manifest.json`, the fixed Golden Structural Reference, any supporting visual corpus, and the intended current garment source before running `ABC PROTOCOL START`.
