# ABC START — chat-visible Delphina slide source handoff

The existing ABC couture project has two distinct objects:

1. **Permanent references**, including `references/fixed/ABC_ARCHIVE_INPUT_5PAGE_REFERENCE.pdf` (format only), the unchanged Italian 18-section Protocol, the separately held ABC visual design reference, and existing locked artwork.
2. **Current garment input**, the actual attachment, Canva-exported page/PPTX, or original photographs supplied for **this** ABC job (for example a Delphina slide).

**Do not substitute permanent references as the current product source.**

## When the user says “ABC START” after displaying an image in chat

1. First look for the exact image/slide's actual attached file in the current Codex task attachments or available workspace uploads. Obtain the *real* source-file path using the platform's supported attachment access; don't infer paths from the chat preview.
2. If access is via a conversation file/library connector, materialize the file using the connector into the task's workspace before executing the existing engine. Do not request an identical second upload until the available source handoff methods have been checked.
3. Create a minimal local JSON source manifest for every actual accessible input file. Use `sha256` if known and a descriptive `look_group` for distinct garments:
   
   ```json
   {"schema_version":1,"attachments":[
     {"path":"/absolute/accessibly-materialized/Delphina.png",
      "sha256":"<actual SHA-256, optional>"}
   ]}
   ```
   
   The paths above are **examples only**, not claims that an attachment is already present.
4. Execute `python -m engine.abc_start --attachment-manifest <actual-manifest.json> --output outputs/<new-unique-run>`. The handoff validates real bytes and hashes before source-backed A3 review generation. This requires no change to the original ABC Protocol.
5. If image bytes are genuinely missing or inaccessible, report `BLOCKED_CHAT_ATTACHMENT_NOT_MATERIALIZED` and state whether the platform offers any permitted one-time export or file materialization action. Do not infer that an inline preview is a downloaded original.
6. If the Delphina slide exists only as a Canva design page and no original image bytes are available, seek **authorized full-page PDF/PPTX export** of that specific page. Do not use transient thumbnail URLs or Canva asset metadata as source files.
7. An input-source A3 PDF is **SOURCE_REVIEW_CREATED_NOT_FINAL**. Actual four-view couture illustrations, technical flats, pattern studies, all 18 sections and independent visual QC are necessary before a professional dossier can be described as complete. No fake approval.

## No repeat of permanent reference attachments

Never ask for the Italian Protocol or fixed five-page archive layout reference again; they already exist in the canonical repository. Only an inaccessible **new garment source** may need materialization, as a one-time workaround. Process current job sources in the same engine and preserve past queue entries.

## Current limitations

The engine cannot access the conversation's binary attachment by reading an image in the LLM's prompt. The ChatGPT/Canva connector and Codex workspace are different systems. A handoff requires that one of the supported tools actually produces a readable file. This guide adds a reliable bridge *after the file becomes available*; it does **not** grant unsupported access to someone else's workspace or a hidden attachment service.
