# Image generation and import workflow

The Codex session exposes an account-level `image_gen__imagegen` capability.
The engine does not call a provider API and does not require an API key. Direct
programmatic invocation from this repository is intentionally unsupported.

Tool-assisted workflow:

1. Use the supported Codex image-generation tool in the conversation when an
   illustration is requested.
2. Save or attach the resulting image through the workspace file workflow.
3. Import it with `engine.assets.inspect_image`, preserving its source file,
   dimensions, SHA-256, view slot, and provenance metadata.
4. Keep generated illustrations separate from original reference assets.

Generated images must be labelled with their provenance and must not be called
original references. If the tool is unavailable, manual import remains the only
supported path; the engine must not simulate generation success.

## Fixed style and selected artwork

The first four-view black dress image shown by the user is the **ABC style
anchor**. Its exact file, native dimensions, and SHA-256 are pinned in
`config/artwork_locks.json`. The second user-shown gold-skirt image is pinned as
a comparison record of style drift. The current skirt review PDF image and the
revised black-dress image have their own separate locks. A lock protects exact
image bytes; it does not certify the garment's visual fidelity or approve an
unfinished dossier.

The two shown images differ in model identity, hair, accessories, line weight,
skin rendering, surface treatment, and styling. Garment design must differ
because they are different looks, but the drawing language should be checked
against the style anchor. A repeated prompt and the same generation tool do
not produce deterministic pixels. Passing a style image as a tool reference
can reduce drift, but it cannot guarantee an identical model or finish.

For every new attempt:

1. Use the owner's locked six-page PDF as a *style* reference and the real garment
   photographs as *design* references. Keep those roles explicit in the prompt.
2. Save each generated candidate under a **new** filename. Never copy it over
   a locked illustration, original photograph, or current PDF image.
3. Compare pose scale, face/hair, silhouette drawing, outlines, shading,
   jewellery and shoes with the anchor; compare garment colour, cut, fabric,
   embellishment, and construction with the garment's own original references.
4. Promote a candidate only after visual review. Update its lock path/hash
   deliberately and record the change; never let a PDF build select the newest
   generated file automatically.
5. Run `python -m engine.artwork_lock` before PDF production. The black-dress
   and skirt renderers also check their selected PNG bytes and fail if changed.

This is a **production guard**, not a deterministic image-generation seed.
Existing locked artwork will remain pixel-identical until someone explicitly
selects a replacement. The gold-skirt reference PDF issue remains separate and
will be handled when the original slide/photo file is provided.
