---
name: tokensaver-docs
description: Answer questions, compare, and summarize attached or local PDF, DOCX, XLSX, HTML, and Markdown using cited evidence. Use for follow-up questions, saved research reports and sources, and converting local documents, images or audio to Markdown.
---

Call `prepare_documents` (OpenCode: `tokensaver_docs_prepare`, CLI: `prepare INPUT`) first for file-to-Markdown conversion, including a photo/image/screenshot. The `output` is a directory. Use the usual route for ordinary image viewing or image questions. Omit model and image-mode arguments by default. Report saved paths and pending image descriptions without opening first-run setup. Change preferences only when requested. An external model requires authorization for its destination. Respect a requested converter or output directory; ask for the source only if it is missing or ambiguous.

After saving a requested research document, call `capture_research` (OpenCode: `tokensaver_docs_capture_research`, CLI: `knowledge capture PROJECT REPORT [SOURCE ...]`) with the report and the specific source files acquired for this request. Keep source URLs in the report. For archived research use `search_research`; for document questions use `context_documents` and cite bounded Markdown evidence.

On `model_incompatible`, offer changing the model or rerunning with `image_mode=save-path` to save image files and display only [이미지] and their relative paths.

For a question about a file in the current project, pass its project directory as `project` to `context_documents` or `prepare_documents`. For earlier documents, search the project archive first.

For Codex, a same-session follow-up can reuse up to four project documents explicitly named in the last read/compare question. The hook pins their archived versions for up to 24 hours, so do not ask the user to repeat the filenames. A comparison question can name two or more project files; the hook only injects a comparison when every named source contributes evidence. If the sources are incomplete, use the normal bounded context tools rather than claiming a complete comparison. A new Codex chat does not inherit the prior session; search the project archive with `knowledge search`.

For OpenCode, continue a same-session document question using the source already associated with that session and the `tokensaver_docs_context` tool; do not re-prepare or resend the whole original. In a new chat, search saved research with `search_research` or the project archive with `knowledge search`.

For an explicit one-request reader model change, pass `reader_runtime` and `reader_model` to the context tool (CLI: `--reader-runtime` and `--reader-model`). Save a default only if requested.
