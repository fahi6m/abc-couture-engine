# abc-couture-engine

## Illustration stability

The first user-shown four-view black-dress image is pinned as the ABC style
anchor. The second user-shown gold-skirt image is retained as a separate
comparison snapshot. Selected artwork is recorded by path, SHA-256, and native
dimensions in `config/artwork_locks.json`; PDF renderers reject altered image
bytes. New image generations must use new filenames and pass visual review
before a selected image is deliberately changed. See
`docs/IMAGE_GENERATION_WORKFLOW.md` and run `python -m engine.artwork_lock` to
check the current locks. The lock preserves exact selected pixels; it does not
make the image-generation tool deterministic.

## Current workflow

For new dossiers, the owner's uploaded `ABC_PROTOCOL_REFERENCE.pdf` is the sole
visual and layout reference. Its byte-identical repository copy is
`references/approved/ABC_AP01_Claramae_Original_6_Page_A4_Reference.pdf`
(SHA-256 `0f9c56d62a5f83cfb6b28271c576b251df9cb8ba9f06d337ad4f12d81d37ec39`).
The Italian 18-section ABC Protocol supplies requirements, and the current
garment's own photographs supply garment facts. `engine.abc_start` ingests supplied garment evidence;
`engine.abc_assemble` assembles actual supplied artwork and original sources
into an A3 candidate dossier; `engine.abc_review_packet` renders each dossier
page beside the matching six-page Claramae structural example and opens an
18-section owner review record. See
[`docs/DIONI_WORKFLOW_AND_REVIEW_PACKET.md`](docs/DIONI_WORKFLOW_AND_REVIEW_PACKET.md)
for the exact Dioni pilot method and the review command.

This pipeline does not autonomously generate garment-specific art or measured
patterns. It does not approve visual fidelity or claim factory readiness.

### Repository layout

- `config/` — configuration schemas and local, non-secret defaults.
- `engine/` — evidence intake, assembly, review and quality gates.
- `templates/` — reusable document and project templates.
- `tests/` — automated checks.
- `protocol/` — source protocol materials and translations.
- `projects/` — project-specific working areas.
- `.agents/skills/abc-couture/` — agent guidance for this repository.

### Protocol status

The original Italian ABC Protocol PDF is preserved byte-for-byte in
`protocol/source/`, with complete extracted text, an 18-section mapping, and an
operational specification. The source remains authoritative; do not infer
garment facts that are absent from supplied references.

### Development

Use Python 3.10 or newer and the dependencies listed in `pyproject.toml`.
Run the available checks with:

```bash
python -m compileall -q engine tests
python -m pytest -q
```

The review packet tests also run with the standard-library test runner:

```bash
python -m unittest discover -s tests -p test_abc_review_packet.py -v
```

Candidate outputs remain marked for owner and atelier review until real
artwork, garment evidence, and explicit human verification support release.
