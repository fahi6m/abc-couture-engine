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

## Phase 1: project scaffold

ABC Couture Engine is currently in its foundation phase. This repository now
contains the directory structure and documentation needed to begin implementation.

### Repository layout

- `config/` — configuration schemas and local, non-secret defaults.
- `engine/` — Python package reserved for the engine implementation.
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

The project intentionally has no runtime dependencies in Phase 1. Use Python
3.10 or newer. Run the available checks with:

```bash
python -m compileall -q engine tests
python -m pytest -q
```

The environment also supports the dependency-free standard-library test runner:

```bash
python -m unittest discover -s tests -v
python -m engine.cli --output-dir outputs
```

The CLI output is a three-page engineering scaffold marked as input-blocked; it
must not be represented as a completed couture dossier without look references.

No API keys or paid external services are required for this phase. Image
generation is intentionally out of scope.
