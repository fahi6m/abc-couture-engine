---
name: abc-couture
description: Work on the ABC Couture Engine while respecting its phased setup and protocol-source requirements.
---

# ABC Couture Engine

Preserve existing repository files and work only within the requested phase.
The original Italian ABC Protocol PDF is preserved in `protocol/source/`.
Consult `protocol/protocol_spec.json` and the extracted text before changing
protocol behavior. Never invent garment facts absent from supplied references;
use the defined evidence labels for uncertainty.

For image work, consult `config/artwork_locks.json` and
`docs/IMAGE_GENERATION_WORKFLOW.md`. Keep the first user-shown four-view image as
the fixed style anchor. Save new image-tool results as new candidates; do not
overwrite locked plates. Verify the selected image's SHA-256 and dimensions
before PDF assembly. Use garment photos for design details and the anchor only
for drawing style; image generation is not deterministic.

Use the existing Codex image tool only where available; no API keys or paid
services are required. Preserve original image bytes, record provenance and
native dimensions, and label generated views PROPOSED / TBC where the source
does not show the geometry. A valid PDF is not proof of visual or technical
protocol compliance.
