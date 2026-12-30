# Changelog

## 0.5.33 — image conversion and release update

- Include the latest merged image-region cropping and OpenCode preview/CI fixes after v0.5.32.
- Synchronize the Python package, Codex and Claude Code manifests, OpenCode package/runtime, and native launcher pins at 0.5.33.

## 0.5.31 — image analysis renewal

- Keep OpenCode image conversions pending until model authorization and image analysis finish; preserve attachments and selected model across follow-ups.
- Send images through OpenCode ACP image content blocks using the configured provider/model and the actual project configuration.
- Preserve image text layout, allow text-only or description-only results, and avoid reusing stale image-analysis cache entries.
- Add cross-platform regression coverage for ACP transport, session cleanup, model selection, and conversion continuation.

## 0.5.30 — release candidate

- Repackage the merged 0.5.29 OpenCode image-conversion state fix as a fresh, consistently versioned distribution.
- Synchronize Python package, OpenCode plugin, marketplace manifests, native runtime, and launcher pins at 0.5.30.
- No additional conversion dependencies or heavier processing stages.

## 0.5.29 — preview

- Fix OpenCode image conversion state handling when the host omits prompt message IDs.
- Synchronize all marketplace manifests, native launcher pins, and plugin runtime pins with the 0.5.29 distribution.
- Keep image-provider consent and the lightweight conversion pipeline unchanged.

## 0.5.28 — preview

- Fix the OpenCode v2 TUI companion to use the `@opencode/plugin/tui` SDK shipped with OpenCode 2.5.1, restoring the searchable TokenSaver model selector.
- Remove obsolete direct OpenTUI dependencies and add focused SDK-loading, model-search, and cleanup tests.
- Keep the server plugin and document-conversion pipeline unchanged; no heavier conversion or OCR dependencies are added.

## 0.5.24 — preview

- For standalone PNG/JPG-to-Markdown requests, direct the active agent to add readable image text to the existing Markdown using its native image capability when available.
- Preserve the source image and Markdown link; do not ask the user to transcribe content already visible in the image.
- Keep embedded PDF/HTML image handling unchanged and report when image text cannot be extracted.
- Keep TokenSaver lightweight: no OCR dependency, no additional runtime, no automatic external vision call, and no new model/provider request.


## 0.5.23 — preview

- Classify OpenCode image-engine input rejections separately from local attachment failures and show a sanitized, actionable diagnostic.
- Add regression coverage for stderr and JSON error responses without exposing request IDs or credentials.
- Add an opt-in live OpenCode image smoke test for authenticated local environments; regular CI does not make model/API calls.
- Keep the plugin lightweight: no new dependencies, no automatic model fallback, and no changes to document conversion pipelines.

## 0.5.22 — preview

- Detect PDF heading sizes using transformed font metrics and preserve paragraph boundaries without adding blank lines after every extracted line.
- Invalidate cached PDF layout data so existing PDFs are prepared again with the corrected structure.
- Keep PDF preparation lightweight: no new dependencies, OCR pipeline, or AI conversion calls.


## 0.5.21 — preview

- Preserve PDF heading hierarchy and paragraph boundaries using font sizes and measured source whitespace.
- Keep PDF preparation local and lightweight: no new dependencies, OCR pipeline, or AI conversion calls.

## 0.5.20 — preview

- Correct PDF text-coordinate transformation and invalidate cached PDF extraction results so reading order is rebuilt with the corrected positions.
- Keep document preparation local and lightweight: no new dependencies, OCR pipeline, or AI conversion calls.

## 0.5.19 — preview

- Publish the current PDF reading-order correction and stable cross-platform process cleanup tests in a version-matched plugin bundle.
- Keep the plugin lightweight: no new dependencies, OCR pipeline, or AI conversion calls.

## 0.5.18 — preview

- Correct PDF text positions by applying the current page transformation matrix before ordering text against embedded images.
- Keep PDF extraction local and lightweight; reuse existing pypdf and PDFium APIs without adding dependencies or AI calls.
- Invalidate cached PDF units so reading order is rebuilt with corrected coordinates.

## 0.5.17 — preview

- Fix PDF embedded-image extraction to use the supported PDFium bounds API.
- Invalidate cached PDF units so previously cached documents are reprocessed with the corrected image extraction.


## 0.5.16 — preview

- Extract embedded PDF images individually and place their Markdown links in reading order using the shared image storage and linking logic.
- Preserve the existing full-page rendering path for scanned and explicitly vision-enabled PDF pages.


## 0.5.15 — preview

- Bump the XLSX conversion format version to invalidate v0.5.13-era cell-address cache entries and regenerate worksheets as row-and-column Markdown tables.

## 0.5.14 — preview

- Render Excel worksheets as Markdown tables while preserving row and column positions, blank cells, formulas and cached values.

## 0.5.12 — preview

- Save converted HTML/HTM Markdown beside each source file and extracted images in a sibling `images/` directory.
- Keep explicit output-directory overrides and prevent generated images from being reprocessed during folder conversions.

## 0.5.11 — preview

- Ship the HTML body-only output fix and balanced site-table column widths in a new native runtime.
- Refresh OpenCode, Codex and Claude Code runtime pins so existing v0.5.10 caches are not reused.

## 0.5.10 — preview

- Synchronize the Python distribution, Codex and Claude Code manifests, OpenCode package/runtime, and native bootstrap launchers at v0.5.10.

## 0.5.9 — preview

- Align the Claude Code marketplace manifest with the Codex manifest and native runtime version.
- Keep the Codex/Claude marketplace package and the OpenCode Git plugin as separate host-specific installation paths.
- Publish marketplace installation and verification status against the v0.5.9 prerelease.

## 0.5.6 — preview

- Show TokenSaver Docs with a document icon and a shorter description in the Codex plugin list.

## 0.5.5 — preview

- Show separate download, verification and per-agent installation status lines while keeping transfer statistics hidden.

## 0.5.4 — preview

- Select agents with an interactive keyboard checklist before installing them together.
- Hide transfer statistics and show concise preparation and installation messages.

## 0.5.3 — preview

- Show detected agents in the unified installer and allow one, several, or all to be selected.
- Open the same plugin installer menu from the macOS and Windows terminal download scripts when no agent is supplied.

## 0.5.2 — preview

- Register all detected Codex, Claude Code and OpenCode installations in one run from the unified ZIP. Print a single project activation command.
- Recognize attachment-first Markdown conversion requests in Korean, Japanese and Simplified Chinese in the OpenCode v2 integration.

## 0.5.1 — preview

- Archive plain-text (`.txt`) originals and link report citations to searchable Markdown copies.
- Add opt-in project research archiving with versioned originals, searchable Markdown evidence and human-readable summaries. Automatic registration uses project-scoped Codex and Claude Code hooks and OpenCode v1/v2 events.
- Add `knowledge enable|disable|sync|search|attach` and the read-only `search_research` tool. The installer prints the project activation command with the installed executable path.
- Prioritize matching evidence within the default 500-token response budget. Return bounded snippets from long lines and include continuation information when it fits.
- Add opt-in snapshots of approved public HTTPS hosts, local Whisper transcription, and standalone image analysis with the selected provider.
- Preserve edited summaries and recheck unresolved citations as materials arrive. Allow exact retrieval of earlier attached transcriptions by original version and conversion ID.

## 0.4.2 — preview

- Register the bundled TokenSaver Docs skill in OpenCode v2 and guard native conversion/model-choice flows against inferred user consent.
- Restrict duplicate OpenCode MCP mutation routes while retaining read-only retrieval tools.
- Preserve an OpenCode conversion request when the assistant asks for image approval before calling the preparation tool.
- Fix portable Codex MCP executable paths so installed plugins expose their bundled tools.
- Restore guarded local OpenCode audio setup with separate model-download and speech-to-text choices, exact source-file checks, and process-tree cleanup on timeout.
- Actual macOS arm64 checks confirmed Codex tool registration and Claude Code/OpenCode HTML conversion. Image and audio host coverage is limited; Windows and Intel Mac real-host behavior remains experimental.

## 0.4.1

- Fix GitHub Actions checkout shallow clone so release tag resolves in CI builds
- Add winter0123 as copyright holder in LICENSE, AUTHORS.md, and NOTICE
- Add SPDX license header and author attribution to Python sources and OpenCode plugin
- Bundle LICENSE, NOTICE, AUTHORS.md in plugin and release artifacts

## 0.4.0

- Rename package, CLI, MCP server, skills, plugin IDs, tool names, environment variables, cache paths, and release assets to TokenSaver Docs. Install using `tokensaver-docs`; Python imports use `tokensaver_docs`.
- This is a breaking rename: existing installations must reinstall. Existing Markdown is preserved; choose a fresh output folder for conversions created by earlier versions.
- Disconnect child CLI stdin from the MCP protocol pipe.

- Public project branding: TokenSaver Docs; legacy command and plugin IDs remain compatible.
- Require Pillow 13 or newer after the pre-publication dependency audit.

## 0.3.4 — local preview

- Handle both OpenCode v1 `filePath` and v2 `path` read arguments; verified first-use and placeholder choices in an actual v2 host.

- Offer first-use conversion model selection or deferral, with request-only selection and explicitly confirmed default saving.
- Distinguish image support, free pricing and lookup failures; ask users to change unsupported models or continue with `[이미지]` placeholders.
- Separate image analysis, image preservation and placeholders in conversion/cache state while retaining legacy flag meanings.
- Expose the choice flow through CLI, MCP and OpenCode tools; automatic HTML reads no longer choose image preservation silently.

## 0.3.3 — local preview

- Let users choose image-only preservation or image text extraction plus a visual description, with reusable analysis for standalone and embedded images.
- Keep image and audio provider choices separate during image preparation, preserve edited Markdown, and report incomplete image analysis.
- Support OpenCode v1 and v2 plugin loading and document the limits of local preview testing.

## 0.3.2 — local preview

- Return matching passages and nearby context from long sections within the requested budget.
- Invalidate obsolete extraction results while reusing available media transcripts, and continue after an oversized input.
- Warn when HTML may contain CSS background images, and report damaged embedded images.
- Prepare embedded-image HTML in the user cache in OpenCode, including read-only source folders.
- Add a reproducible synthetic HTML token comparison and clarify distribution status.

## 0.3.1 — local preview

- Deterministic HTML extraction with preserved photos, original order and Markdown tables.
- English asset names, local resource checks, image-change detection and explicit optional transcription.
- One-call offline preparation tools and concise tool-first skills for small/free models.
- OpenCode v1 native-read redirection for embedded-image HTML; no model-generated conversion scripts.
- HTML structure and image transcription reuse without overwriting edited outputs or photos.

## 0.3.0 — local preview, not yet published

- Shared complete conversions and media units across output folders and agents.
- Cross-output partial resume, unit reuse after source changes, explicit refresh,
  integrity checks and process-level deduplication.
- One-call document context with bounded JSON evidence and continuation metadata.
- Checksum-verified local plugin installation and self-contained OpenCode JS.
- Bundled CPU whisper-cli builds and explicit multilingual model setup.
- macOS and Windows release installer scripts and build/archive workflows.
- Preserved source files, edited outputs and verifiable legacy conversion results.
- Bundled PDFium rendering and upstream/dependency notices; no external Poppler required.
- Version-matched release installation, registration rollback and a manual draft-release workflow.
- Combined multi-platform archive verification and documented GitHub Releases installation/updates.

## 0.2.0

- CLI, optional MCP, skills, extraction/transcription, bounded read/search,
  standalone packaging and initial synthetic comparison.
