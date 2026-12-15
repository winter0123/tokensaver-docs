---
name: tokensaver-docs
description: ALWAYS use for questions, comparisons, summaries, or fact-finding about attached or local documents, including follow-ups. Convert documents to reusable Markdown, capture saved research reports and sources, and search past research for cited evidence.
---

# TokenSaver Docs — marketplace package

This Git-sourced package is a **SKILL + CLI** plugin for Codex and Claude Code. Do not ask the user to install or configure an MCP server. The existing TokenSaver Docs conversion engine and caches are unchanged.

Locate this installed `SKILL.md` and resolve the plugin root as its grandparent directory (`skills/tokensaver-docs/SKILL.md` → plugin root). Do not assume the current working directory.

## Automatic document routing

Do this automatically; the user does not need to mention TokenSaver Docs. When the user asks a question about, compares, summarizes, or asks to find facts in a local document, run `context` on the named file before answering and cite its returned path and line ranges. For an attached document, use its local path when the host exposes one. Do not read a whole local document into the model when bounded context can answer the request. If the host exposes attachment content but no local path, answer from the attachment and do not claim that it was archived or converted. For a same-session Codex follow-up, use the hook-provided evidence when present; otherwise use the saved project context without asking the user to repeat a known filename.

When the user asks to convert a file, create Markdown, or save a research report, run the matching preparation or capture command without waiting for a product/tool name. Do not run document-reading commands for ordinary code edits or non-document conversation.

- macOS: `sh "<plugin-root>/scripts/run.sh" COMMAND [ARGS...]`
- Windows: `powershell.exe -NoProfile -File "<plugin-root>\scripts\run.ps1" COMMAND [ARGS...]`

The first invocation downloads the pinned `v0.5.9` native archive from the official TokenSaver Docs GitHub Release, verifies its SHA-256 against the published checksums, and stores the binary in per-user cache. **Inform the user before first download and obtain approval when necessary.** No manual MCP registration or runtime PATH setup is needed. A new version requires updating the pinned release in the launchers. Supported binaries: macOS arm64/x64 and Windows x64. Linux is not covered by binary bootstrap. Network access, execution policy and download size can affect first use.

## Conversion

Run `prepare INPUT --project PROJECT` with the current project directory for a local file or folder conversion. HTML/HTM Markdown is saved beside each source file by default, with extracted images in a sibling `images/` folder. An explicitly supplied `--output DIR` is respected for any format. Use saved preferences automatically and report the returned paths and any pending image descriptions. **Image-to-Markdown includes both preserving the original image reference and extracting readable image text/description by default.** If preparation reports pending image analysis, this is an intermediate state, not a completed conversion: follow the existing service/model selection and one-time destination disclosure/authorization flow, then rerun preparation for the same source with `image_mode=analyze` and the exact selected model. Do not ask whether extracted contents should be added; this is already part of the conversion request. Do not use untracked native chat vision. If a model is already configured and authorized, reuse it without asking again. Preserve the image and report the exact failure if analysis fails. For screenshot tables, retain Markdown row/column structure where legible. On a fresh install, do not silently complete image-containing conversions as preserve-only. Use `preferences` to change defaults only on request. External image analysis requires authorization for the selected destination.

## Research saved to files

After saving a requested research document, run `knowledge capture PROJECT REPORT [SOURCE ...]` with the explicit report and source paths from this request. Keep source URLs in the report. For previous research, use `knowledge search PROJECT "query" --max-tokens 500`.

For document questions use `context INPUT "focused query" --max-tokens 1200 --project PROJECT` first, using the active project directory and reusing the archived Markdown. For a same-session Codex follow-up, the hook can reuse up to four project documents explicitly named in the last read/compare question, pinned to their archived versions for up to 24 hours; do not ask the user to repeat their filenames. A comparison question can name two or more files, and the hook retrieves bounded evidence from each source. For follow-ups in a new chat about saved documents, use knowledge search in the same project. Cite returned path and line ranges. Limit evidence rather than dumping entire documents.

Keep focused clause summaries on their literal evidence. For a whole-document summary, cover evidence across sections and continue from `next` with bounded reads when results are truncated. Do not present partial excerpts as a complete summary or send them through a configured reader model for another narrowing pass.

If a TokenSaver tool or runtime fails, report the precise cause and stop. Do not read the original file or attachment with generic filesystem/search tools as a fallback; that bypasses archival and bounded retrieval and can resend the full document. Retry only after the runtime problem is resolved or when the user explicitly asks for direct reading. Do not fall back to unverified downloading or executing code. Installing this marketplace package does not modify legacy `tokensaver-docs-marketplace` entries. Avoid enabling both legacy and new plugin copies at once.

On `model_incompatible`, offer changing the model or rerunning with `--image-mode save-path` to save image files and display only [이미지] and their relative paths.

If the user explicitly asks to configure a separate document-reading model, use `reader --runtime HOST --model MODEL`. Tell the user that the selected service receives the question and candidate passages. Use `reader --runtime local` to restore local evidence search.

For an explicit one-request reader model change, pass `reader_runtime` and `reader_model` to the context tool (CLI: `--reader-runtime` and `--reader-model`). Save a default only if requested.
