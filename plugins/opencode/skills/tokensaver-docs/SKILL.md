---
name: tokensaver-docs
description: Find answers and cite Markdown lines from local PDF, DOCX, XLSX, HTML or Markdown. Use after saving requested research reports and to archive their sources. Also convert local files, including images and audio, to Markdown.
---

For image-to-Markdown, inspect any standalone image visible in the active conversation model FIRST; use the current model directly before calling `prepare_documents`. For image-to-Markdown, inspect a standalone image with the active conversation model BEFORE calling `prepare_documents` (OpenCode: `tokensaver_docs_prepare`, CLI: `prepare INPUT`). For image-to-Markdown requests, inspect the image with the active conversation model BEFORE calling `tokensaver_docs_prepare`. Do not show any model/service selection question when that model can inspect the image. Only use the separate service/model selector when the active conversation model explicitly cannot inspect the source image. For text-only files, call it first. HTML/HTM Markdown is saved beside its source file by default, with extracted images in the shared sibling `images/` folder. If an output directory is explicitly supplied, it is respected. Use only the returned output path.

**Image-to-Markdown uses the active conversation model first when the image is available to that model.** For a standalone image attached or otherwise visible in the current conversation, inspect it directly with the current model; do not show a separate model picker or start another model session. Preserve the original image through `tokensaver_docs_prepare` and pass Markdown-formatted OCR plus a concise visual description in its `image_analysis` argument. The plugin inserts the supplied analysis after the preserved image reference. Keep readable tables as Markdown tables, preserve reading order, and mark illegible text rather than guessing.

Use the separate image-model selection workflow below only when the active conversation model cannot inspect the source image. Never silently switch models. Embedded images inside a local document that the current conversation has not exposed are not considered analyzed; preserve them and use the explicit fallback workflow. Do not report completion until the Markdown contains both the original image reference and its analysis.

For text-only files, prepare once and finish. For image-containing files, follow the image workflow below. Never ask a second question such as "Should I add the text to the Markdown?" The request to convert to Markdown already includes that work. Respect a requested converter or output directory; ask for the source only if it is missing or ambiguous.

After saving a requested research document, call `capture_research` (OpenCode: `tokensaver_docs_capture_research`, CLI: `knowledge capture PROJECT REPORT [SOURCE ...]`) with the report and the specific source files acquired for this request. Keep source URLs in the report. For archived research use `search_research`; for document questions use `context_documents` and cite bounded Markdown evidence.

Keep focused clause summaries on their literal evidence. For a whole-document summary, cover evidence across sections and continue from `next` with a bounded read when the result is truncated. Do not present partial excerpts as a complete summary or send them through a configured reader model for another narrowing pass.

If a TokenSaver document tool or its runtime fails, report the exact error and stop. Do not read the original file or attachment with generic filesystem/search tools as a fallback; that bypasses archival and bounded retrieval and can resend the full document. Retry only after the runtime problem is resolved or when the user explicitly asks for direct reading.

## Image model setup for image-to-Markdown conversion

Use the separate service/model selector only when the active conversation model cannot inspect the source image. If it can inspect the image, use the current-model path above and do not show a picker. Never silently substitute another model.

Use the existing service and model selector:

1. **Analysis service** — only for the first `이미지·글자·설명 넣기`.
   Use `question` with header **`TokenSaver 서비스`** and question
   "이미지 분석에 사용할 서비스(플랫폼)를 먼저 선택하세요."
   Options: `GPT / Codex`, `Claude Code`, `OpenCode`,
   `로컬 LLM`, `API / OpenRouter`. Never show a specific provider's model
   list before this selection. The conversion model is independent of the
   chat model and from any account subscription.
2. **Local service** — only when `로컬 LLM` was chosen. Show options
   `Ollama`, `LM Studio`, `OpenAI 호환 서버` using header
   `TokenSaver 로컬 제공자`.
   Ollama/LM Studio use their validated local defaults; for an OpenAI-
   compatible LAN service, request a user-supplied validated URL when one
   is not already configured. Do not invent endpoints or contact unknown
   intranet services. Local analysis does not send images to a cloud
   provider, and no external transfer approval should appear.
3. **Browse actual models for the chosen service**. Call
   `tokensaver_docs_opencode_models` for OpenCode, otherwise
   `tokensaver_docs_list_image_models` with provider `codex`, `claude`,
   `openrouter`, `ollama`, `lmstudio`, or `openai_compatible`
   as selected. Present model IDs from the returned catalog as actual
   clickable `question` options, not free-form instructions. Do NOT
   assume a fixed number of models, invent model names, or imply that a
   catalog entry certifies login, account access, pricing or vision support.
   Use `query`, `limit` and `offset` to support search and page changes.
   Include `다음 모델 보기` / `이전 모델 보기` navigation options
   as needed; selecting these must fetch another page, not choose a model.
   Set the question header to exactly **`TokenSaver 모델`** so that the
   companion terminal-UI picker can detect the model form.
   The user should NEVER need to type a model ID manually. Search terms
   are optional.

   **Search UI:** The OpenCode TUI package now exports `./tui`. When the
   terminal host loads it, the `TokenSaver 모델` question opens an
   independent, searchable native `ui.dialog.select` list (as in `/model`)
   and submits that selected option to the original question form. The
   selected model does NOT alter OpenCode's conversation model. Do not
   ask the user to run `/model` or `/tokensaver-model`.
   If the TUI part is unavailable, the ordinary native question form with
   actual model options and next/previous pages still works; never require
   a manually typed model ID.
4. **Choose a model and proceed**. Put a disclosure IN THE MODEL SELECTION
   QUESTION ITSELF: "이미지 분석 모델을 선택하세요. 선택한 모델은 이후 변환에도
   기본값으로 저장됩니다. 외부 서비스를 선택하면 해당 서비스로 이미지가 전송됩니다."
   When using a local backend also say that processing is local only.
   The plugin records the selected exact catalog entry, saves the first-run
   preferences and associates the user's informed selection with that
   specific destination. Then call `tokensaver_docs_prepare` on the original
   source immediately, WITHOUT an additional approval prompt. An existing
   separate `이번에만 허용` UI selection also authorizes THIS conversion:
   never ask for the same permission again. This one-time approval by itself
   must NOT be silently upgraded into permission for all future transfers.

For an external model, choosing it after the visible future-use and data
destination disclosure is an informed selection of the persistent default,
rather than requiring a separate repetitive consent form. If the question
did not disclose that destination or future-use scope, do not assume
persistent authorization; use an accurate option in the UI. Do not
misrepresent a cloud model behind OpenCode as a local model.

When a provider/model fails, report that exact failure without silently
switching platforms or models. Do not turn a failed question UI into a
request to type answers in the chat. If the requested model list cannot be
retrieved, explain the error and offer selectable alternatives, such as
another service or image preservation. Never upload raw documents or image
bytes merely to enumerate models.

The OpenCode question tool may display a built-in "Type your own answer"
fallback, but the user should not HAVE to use it to choose a listed model.
Do not treat an arbitrary free-text model/service name as an option selection.
The service-picker stage is mandatory ONLY for fallback conversions where the
active conversation model cannot inspect the image. Never show this picker or
enumerate other providers' models for an image already analyzed by the current
conversation model.
Keep form selection, page navigation and optional search sufficient for normal
operation. The plugin and the native runtime own the conversion; never
write custom shell scripts or read raw HTML/Base64 to work around a failure.

On `model_incompatible`, offer changing the model or rerunning with `image_mode=save-path` to save image files and display only [이미지] and their relative paths.

For a same-session follow-up question after a completed conversion, reuse the source already associated with the conversation and call `tokensaver_docs_context`; do not re-prepare or resend the full source. A new chat does not inherit this session source, so use `tokensaver_docs_search_research` or the project archive search tool for saved material.

For an explicit one-request reader model change, pass `reader_runtime` and `reader_model` to the context tool (CLI: `--reader-runtime` and `--reader-model`). Save a default only if requested.
