---
name: tokensaver-docs
description: Find answers and cite Markdown lines from local PDF, DOCX, XLSX, HTML or Markdown. Use after saving requested research reports and to archive their sources. Also convert local files, including images and audio, to Markdown.
---

For image-to-Markdown, inspect a standalone image with the active conversation model BEFORE calling `prepare_documents` (OpenCode: `tokensaver_docs_prepare`, CLI: `prepare INPUT`). For text-only files, call it first. HTML/HTM Markdown is saved beside its source file by default, with extracted images in the shared sibling `images/` folder. If an output directory is explicitly supplied, it is respected. Use only the returned output path.

**Image-to-Markdown uses the active conversation model first when the image is available to that model.** For a standalone image attached or otherwise visible in the current conversation, inspect it directly with the current model; do not show a separate model picker or start another model session. Preserve the original image through `tokensaver_docs_prepare` and pass Markdown-formatted OCR plus a concise visual description in its `image_analysis` argument. The plugin inserts the supplied analysis after the preserved image reference. Keep readable tables as Markdown tables, preserve reading order, and mark illegible text rather than guessing.

Use the separate image-model selection workflow below only when the active conversation model cannot inspect the source image. Never silently switch models. Embedded images inside a local document that the current conversation has not exposed are not considered analyzed; preserve them and use the explicit fallback workflow. Do not report completion until the Markdown contains both the original image reference and its analysis.

For text-only files, prepare once and finish. For image-containing files, follow the image workflow below. Never ask a second question such as "Should I add the text to the Markdown?" The request to convert to Markdown already includes that work. Respect a requested converter or output directory; ask for the source only if it is missing or ambiguous.

After saving a requested research document, call `capture_research` (OpenCode: `tokensaver_docs_capture_research`, CLI: `knowledge capture PROJECT REPORT [SOURCE ...]`) with the report and the specific source files acquired for this request. Keep source URLs in the report. For archived research use `search_research`; for document questions use `context_documents` and cite bounded Markdown evidence.

Keep focused clause summaries on their literal evidence. For a whole-document summary, cover evidence across sections and continue from `next` with a bounded read when the result is truncated. Do not present partial excerpts as a complete summary or send them through a configured reader model for another narrowing pass.

If a TokenSaver document tool or its runtime fails, report the exact error and stop. Do not read the original file or attachment with generic filesystem/search tools as a fallback; that bypasses archival and bounded retrieval and can resend the full document. Retry only after the runtime problem is resolved or when the user explicitly asks for direct reading.

## Image model fallback for image-to-Markdown conversion

The active conversation model is the default image-analysis model. If the standalone source image is visible in the current conversation, inspect it directly BEFORE calling `tokensaver_docs_prepare`. Do not show any model/service selection question, do not ask which model to use, and do not invoke Claude CLI, Codex CLI, OpenRouter, or another model. Pass the resulting Markdown OCR and concise visual description in the `image_analysis` argument of the single `tokensaver_docs_prepare` call.

Only use the separate service/model selector when the active conversation model explicitly cannot inspect the image, or when an embedded image is not exposed to the conversation. In that exceptional case, explain that the current model cannot access the image and show the existing fallback selector. Never show the fallback selector merely because TokenSaver's own runtime has no image model configured; the current conversation model has already performed the analysis in that path. Never silently switch models.

When the user selects a fallback model, use the existing service-first and model-catalog workflow. Disclose the exact destination and whether the image leaves the device before the user confirms. Never persist external-transfer permission implicitly. If the user declines or cancels, preserve the original image and stop analysis.
For a same-session follow-up question after a completed conversion, reuse the source already associated with the conversation and call `tokensaver_docs_context`; do not re-prepare or resend the full source. A new chat does not inherit this session source, so use `tokensaver_docs_search_research` or the project archive search tool for saved material.

For an explicit one-request reader model change, pass `reader_runtime` and `reader_model` to the context tool (CLI: `--reader-runtime` and `--reader-model`). Save a default only if requested.
