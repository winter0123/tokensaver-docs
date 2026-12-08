# TokenSaver Docs — preview status

## v0.5.9 public preview

- Published the v0.5.9 prerelease with platform-specific Codex, Claude Code and OpenCode bundles, plus unified platform archives and SHA-256 checksums.
- The Codex and Claude Code marketplace package is located in `marketplace-plugin/`; OpenCode remains a separate Git plugin under `plugins/opencode/`.
- Codex and OpenCode manifests/launchers already reported v0.5.9. This update aligns the Claude Code manifest version with the same release.
- [Release and downloads](https://github.com/winter0123/tokensaver-docs/releases/tag/v0.5.9) · [Source CI](https://github.com/winter0123/tokensaver-docs/actions/runs/47736693491)

## v0.5.6 public preview

- The Codex package includes the TokenSaver Docs display name, document icon and shorter description.
- [Release and downloads](https://github.com/winter0123/tokensaver-docs/releases/tag/v0.5.6) · [Build results](https://github.com/winter0123/tokensaver-docs/actions/runs/44465201694)

## v0.5.5 public preview

- The installer shows download and verification stages and identifies each selected plugin before registration.
- [Release and downloads](https://github.com/winter0123/tokensaver-docs/releases/tag/v0.5.5) · [Build results](https://github.com/winter0123/tokensaver-docs/actions/runs/44458720586)

## v0.5.4 public preview

- Interactive macOS and Windows launchers show a keyboard checklist. The macOS checklist was tested in a pseudo-terminal, including navigation, checkmarks and saving only selected agents.
- [Release and downloads](https://github.com/winter0123/tokensaver-docs/releases/tag/v0.5.4) · [Build results](https://github.com/winter0123/tokensaver-docs/actions/runs/44457059260)

## v0.5.3 public preview

- The terminal downloader and unified ZIP open the same multi-select menu for
  installed Codex, Claude Code and OpenCode CLIs.
- [Release and downloads](https://github.com/winter0123/tokensaver-docs/releases/tag/v0.5.3) · [Build results](https://github.com/winter0123/tokensaver-docs/actions/runs/44440865059)

## v0.5.2 public preview

- The unified ZIP installer detects and registers installed Codex, Claude Code
  and OpenCode CLIs in one run. It prints one research activation command for
  the project. Individual agent archives are also available.
- [Release and downloads](https://github.com/winter0123/tokensaver-docs/releases/tag/v0.5.2) · [Build results](https://github.com/winter0123/tokensaver-docs/actions/runs/44438333027)

## v0.5.1 public preview

- The public release includes unified installers and agent-specific ZIPs for
  Apple Silicon, Intel Mac and Windows x64.
- Source CI and all three native bundle jobs passed. Real host coverage is
  described in the local verification section below.
- [Release and downloads](https://github.com/winter0123/tokensaver-docs/releases/tag/v0.5.1) · [Native build results](https://github.com/winter0123/tokensaver-docs/actions/runs/44434418827)

## Local macOS verification of the unreleased archive

- The three Apple Silicon bundles built and passed manifest checksum checks.
  The source suite passed 253 tests with 7 environment-dependent skips.
- Codex archived a synthetic research task and retrieved the saved evidence in
  a fresh session. This run exposed an inbox `.txt` omission. After the fix,
  the report linked both the original text file and the converted Markdown.
- OpenCode v2 archived a Markdown file and retrieved its evidence in a fresh
  session. The agent added details to the synthetic source. Archive integrity
  preserves the submitted file's bytes and does not verify the claims in them.
- Claude Code passed manifest validation and a bundled project-hook replay.
  An authorized public HTTPS snapshot was also archived locally.

## Research automation follow-up — local development

- Added OpenCode v1 capture hooks and project-scoped Codex and Claude Code hooks.
- Added opt-in public HTML snapshots, local Whisper transcription and approved
  standalone image analysis. Tests use mocked responses, local fixtures and
  host event replay.
- Live host verification and publication for these changes are deferred.

## Earlier unreleased research archive checks — 2026-11-19

- Built local Apple Silicon macOS bundles for Codex, Claude Code and OpenCode. A clean-shell activation test used the command printed by the installer.
- In Codex 0.169.1, the project hook archived a natural-language research task and generated a report. A later session retrieved the archived line evidence through the bounded CLI search after MCP approval was unavailable.
- OpenCode v2 coverage includes packaged plugin tests and replay of capture and follow-up hooks. The latest live retest hit the provider's daily free-model limit. OpenCode v1 supports archived search and manual sync.
- Claude Code manifest and bundled hook input/output passed local checks. Authenticated Claude Code and real Windows or Intel Mac installation are outside this verification.
- Final source suite passed 243 tests and skipped 7. The [synthetic research benchmark](../benchmarks/README.md#project-research-archive) measures response tokens using cl100k_base. Billing and real-world savings were outside its scope.

## v0.4.2 preview — 2026-11-11

- [Release and downloads](https://github.com/winter0123/tokensaver-docs/releases/tag/v0.4.2). Fixes Codex portable MCP executable paths and OpenCode approval continuation when the assistant asks before using preparation.
- 237 local tests passed (7 environment skips); dependency audit found no known vulnerabilities. Final source CI passed on Linux, Windows and macOS with Python 3.11/3.13. [Native release CI](https://github.com/winter0123/tokensaver-docs/actions/runs/42935723141) passed on Windows x64 and both Mac CPU targets; all twelve uploaded ZIP digests match the checksum list.
- macOS arm64: Codex CLI exposed all ten tools with the corrected command; Claude Code and OpenCode converted HTML. Both produced approved image Markdown with extracted text, a description and a linked image. Their full image conversations remain incomplete because of a later host budget/time limit.
- OpenCode can still attempt blocked follow-up reads and may use its default output directory if the model omits a requested one. Stop a stalled turn after output creation and use the generated file.
- Windows/Intel Mac real-host behavior, complete Codex image flows, live local audio conversations and universal automatic routing remain unverified. This is a preview, and official directory listings remain separate.

The remaining sections record earlier validation for the versions named there.

## Natural-language conversion check — 2026-11-09

- PASS: the published macOS arm64 OpenCode bundle in OpenCode 2.1.3 selected `tokensaver_docs_prepare`, then `tokensaver_docs_read`, for a Korean request to convert a local HTML file to MD. The prompt did not specify the plugin or tool name and did not provide a conversion command. The output preserved the refund deadline and table amount.
- A second request with a neutral temporary directory also produced the correct Markdown via preparation/read tools, but first attempted `webfetch` and `execute`; both were denied by test permissions. This failed the strict direct-routing criterion, even though conversion succeeded. Do not describe automatic first-tool selection as deterministic.
- This fixture had no images and used an isolated configuration where model setup was already deferred. It does not establish first-use consent behavior or every host/model's routing. Codex/Claude natural-language conversations have not been checked by this test. Skill/tool selection remains a host/model decision.
- README examples now start with ordinary chat requests; source CLI commands remain a separate path. No runtime change or reinstall is needed for this documentation correction.

## Direct OS download correction — 2026-11-09

- Added three unified platform ZIPs to v0.4.0. README buttons now link directly to Windows x64, macOS arm64 or macOS Intel ZIP assets; Linux is a source-install text link.
- Unified archives share identical files and preserve each selected agent bundle byte-for-byte. The installer asks for the agent, reconstructs its bundle, then delegates checksum verification and registration to the existing runtime.
- PASS: actual macOS arm64 unified archive extraction, OpenCode selection and plugin registration. Source tests verify reconstruction for all nine bundles and launcher success/failure behavior. Windows launcher validation runs where PowerShell is available; real Windows unified installation remains unverified.

## v0.4.0 public prerelease — 2026-11-09

- Published [v0.4.0](https://github.com/winter0123/tokensaver-docs/releases/tag/v0.4.0): nine agent/platform ZIPs, checksum list, macOS and Windows installers.
- [Native CI](https://github.com/winter0123/tokensaver-docs/actions/runs/42567604302) passed on macOS arm64/x64 and Windows x64, including bundled executable and OpenCode tests. All archive contents, version metadata and release asset hashes were checked.
- macOS arm64: actual plugin registration passed for Codex 0.167.0, Claude Code 2.1.292 and OpenCode 2.1.3. CI-produced executable passed two local document/rendering tests. Installed runtimes served MCP HTML preparation with literal image placeholders.
- Fresh actual OpenCode 2.1.3 native-tool session: free OpenRouter model analyzed five synthetic images, then reused the same input with zero extra image calls. No source/shell fallback was counted.
- Windows/Intel Mac real agent installation and actual Codex/Claude model conversations remain unverified. These host combinations are experimental. Linux has source installation only. Official marketplace listings remain separate.
- Earlier sections below are historical preview records.

## 0.4.0 complete rename — 2026-11-09

- Package/CLI/plugin identity: `tokensaver-docs`; Python imports and OpenCode tool prefix: `tokensaver_docs`.
- PASS: [source CI across all six OS/Python combinations](https://github.com/winter0123/tokensaver-docs/actions/runs/42565514725). Local suite: 190 tests, six environment skips, no failures.
- PASS: rebuilt macOS arm64 executable format/rendering checks (two tests) and bundled OpenCode integration (three tests). Clean wheel contains only the renamed package and skill; dependency audit reports no known vulnerabilities.
- Existing installations must reinstall under the new ID. Settings and caches use the new name; when upgrading elsewhere, choose a fresh conversion output folder to keep prior Markdown and state untouched. Older local build artifacts were archived outside the checkout.
- At the rename checkpoint, no public binary was available. The later public prerelease and live recheck are recorded above; npm/PyPI and official marketplace listings remain unpublished.

## Native OpenCode v2 preparation — 2026-11-09

- Added native `tokensaver_docs_prepare`, `tokensaver_docs_setup_model` and `tokensaver_docs_read` registration before the compatibility MCP transform. Preparation no longer depends on finding a background MCP tool; these wrappers call the bundled runtime with structured arguments, without model-written shell commands. MCP remains available for compatibility and other tools.
- PASS: a fresh OpenCode 2.1.3 session on macOS arm64 called native `tokensaver_docs_prepare` twice with a completely empty dedicated cache. Free OpenRouter `nvidia/nemotron-3.5-super-vl:free` analyzed five unique synthetic images (six positions including a duplicate): `ready`, five calls, then `ready`, zero calls. No other tools, source reads, CLI/shell fallback or shared earlier cache were used.
- The new verification script rejects CLI/source-read fallback and damaged logs, records actual tool results and isolates each run. 189 source tests passed with six environment skips. Evidence and reviewed Markdown: `qa/opencode-native-20261109/`.
- Final bundles: `dist/model-choice-pqMv8h/plugins-native-verified/`, archives: `release-native-verified/`. This is verification of the native plugin path, not a claim that the separate MCP cold-start issue in OpenCode has been fixed upstream. Global installations remain unchanged.


## Live image analysis with supplied API key — 2026-11-09

- PASS: the product source CLI, invoked by OpenCode, analyzed five synthetic images with the free OpenRouter `nvidia/nemotron-3.5-super-vl:free` model. Six HTML image positions included one duplicate: five initial image calls and zero on repeat. Refund text/amount, chart values, flow direction, no-text illustration and obscured order number were checked against the original images. Preserved image bytes matched.
- PASS: the packaged executable reused these results twice with zero extra image calls; the saved default model was unchanged. The key was supplied only in process environment and was absent from QA model logs.
- NOT_ESTABLISHED: live vision analysis through the actual OpenCode MCP tool. The host sometimes failed to discover the tool and used source CLI instead. This is separate from earlier successful first-setup/placeholder MCP sessions. A new inference through the packaged binary was not separately repeated.
- Minor quality issues: repeated HTML title/h1 and verbose descriptions. Evidence: `qa/opencode-034-tosyr054/live-vision-report.md` and `actual-vision-output/` (private/ignored).


## OpenCode 2.1.3 live verification — 2026-11-09

- PASS: the actual OpenCode host with a free OpenRouter chat model displayed first-use setup and image-incompatible model choices, then prepared synthetic HTML with literal `[이미지]` and correctly read the refund deadline and exception from Markdown.
- Fixed a live-host mismatch: v2 read uses `path`, while the hook recognized only `filePath`. Both are now supported; the actual host rejected raw embedded HTML reads after the fix. 185 source tests passed with six environment skips; the corrected bundled OpenCode tests (3) also passed.
- A request-only vision model selection reached the converter and left the saved default unchanged. Actual vision inference was BLOCKED by a missing `OPENROUTER_API_KEY`; OpenCode stored authentication is not automatically shared with the converter.
- The free chat model also made unnecessary tool calls and bypassed the read hook using shell. The hook is not a sandbox for shell, grep or other tools; host behavior cannot be guaranteed by skill instructions. Only synthetic files were used.
- Updated local bundles: `dist/model-choice-pqMv8h/plugins-v2-read-fix/` and `release-v2-read-fix/`. Earlier `plugins/` in that folder lacks the live read-argument fix. Local detailed evidence: `qa/opencode-034-tosyr054/report.md` (ignored/private QA).


## 0.3.4 model-choice and placeholder preview

- First-use preparation offers conversion model selection or deferral. `setup-model` inspects a user selection; request-only choices do not save defaults, and saving requires explicit confirmation. Legacy provider settings remain readable.
- Image support and price are separate checks. An image-incompatible selection asks users to change models or keep ordinary document text with `[이미지]` at known image positions, without image links/text/descriptions. Unknown support and lookup failures are reported separately; no local OCR fallback is added.
- CLI `prepare --image-mode analyze|preserve|placeholder`, request-specific `--model-provider`/`--model`, MCP and OpenCode carry the selection flow. Manually consenting to an unverified model does not bypass known incompatibility or OpenRouter's price checks. The conversion model is distinct from the host chat model.
- PASS: 184 source tests with six environment-dependent skips; independently two native standalone tests and three bundled OpenCode loader/selection tests passed on macOS arm64. All three bundle and release-archive checksums, dependency checks and Git whitespace checks passed.
- PASS: the native executable queried public OpenRouter model metadata, selected `liquid/lfm-3-1.7b:free` as an image-incompatible model, returned the model-change question without creating output, then preserved HTML text order with `[이미지]` and zero inference calls after explicit placeholder selection. The check used synthetic input and isolated temporary settings; no API key or inference request was used.
- Final local artifacts: `dist/model-choice-pqMv8h/runtime/`, `plugins/` and `release/`. Verification logs are in that parent folder. These are local previews; prior global installations were not replaced. The 0.3.3 records below refer to the previous build.
- NOT_RUN: this new flow with actual model calls in live Codex, Claude Code and OpenCode sessions; Windows/Intel Mac, remote CI and public publication. Model metadata does not establish account availability, and each host controls its user-question UI.

## 0.3.3 image-content local preview

- Image preparation asks whether to preserve images alone or also include visible text and a visual description. The same analysis is reused for standalone and embedded images. Missing models and failed images are reported; edited Markdown is preserved and excluded from automatic context evidence until the conflict is resolved.
- Image and audio provider choices are separate in image preparation and `convert_documents`. Existing `convert` defaults remain compatible; the `context_documents` provider switch enables both kinds and requires consent for both.
- PASS: 150 source tests, including six environment-dependent skips; independently two native standalone tests and three bundled OpenCode loader/hook tests passed on macOS arm64. All three final bundle checksums, `pip check`, and Git whitespace checks passed.
- PASS: five synthetic image fixtures were inspected with OpenCode and the free OpenRouter `nvidia/nemotron-3.5-super-vl:free` model: text, no-text illustration, chart, flowchart and obscured text. This was a direct model check, not an end-to-end call through the packaged converter; usage totals and general accuracy were not established.
- Final local artifacts: `dist/image-content-NZuGnm/runtime-final/`, `plugins-final/` and `release-final/`. Earlier folders in that directory predate the final scanned-PDF fix. These are local previews, not published releases.
- NOT_RUN: actual image analysis through the packaged provider integration, current preview in live Codex/Claude sessions, fresh OpenCode v1/v2 host sessions with this build, Windows/Intel Mac, remote CI, and public publication. Global installations were not replaced.

## OpenCode v2 local compatibility

- The OpenCode bundle exposes a v2 plugin definition that registers the existing local MCP server and read hook; the v1 implementation remains available through its named export.
- The local installer chooses the v1 or v2 loader from the installed OpenCode major version. Reinstall after changing major versions.
- PASS: OpenCode 2.1.3 on macOS arm64 loaded the plugin and connected its MCP server in a temporary project. OpenRouter `nvidia/nemotron-3.5-lightning:free` invoked `prepare_documents` for five user HTML files; 35 images were left untranscribed, and each document has review warnings. Output: `qa/opencode-v2-output/`.
- PASS: 109 source tests (6 environment-dependent skips), plus 3 bundled OpenCode tests and 3 installer tests. A v2 loader was installed into an isolated temporary configuration.
- Bundle preview: `dist/opencode-v2-preview-20261106/opencode/`.
- NOT_RUN: v2 native read redirection in a real session, actual v1 host after this change, Windows/Intel Mac, image transcription, public release or modification of global OpenCode settings.

## Latest: 0.3.2 local review fixes

- Long-section context prioritizes the matching lines and nearby text within the response budget; omitted material remains marked as truncated.
- Shared cache keys include extraction versions where needed, preserve previous outputs and reuse available media transcripts. Oversized input files no longer stop a folder run.
- HTML preparation flags possible CSS background image omissions and catches invalid or oversized image errors. CSS images are not extracted.
- OpenCode v1 redirects literal embedded-image URIs, including UTF-16 HTML, into a per-source user cache. HTML entities in a URI can evade the read hook; call `tokensaver_docs_prepare` for preparation.
- PASS: 108 source tests, with five environment-dependent skips; separately the final macOS arm64 standalone tests (2) and final bundled OpenCode tests (2) passed. The remaining Windows-only test was not run.
- PASS: final native HTML preparation and repeated reuse with zero provider calls, including the refund rule and exception; all three final plugin bundle checksums verified. `pip check` and `git diff --check` passed.
- Synthetic HTML benchmark: in one local run the original HTML, full Markdown and bounded JSON were estimated at 308, 207 and 379 `cl100k_base` tokens respectively. Paths affect counts; model usage and accuracy were not measured.
- Current artifacts: `dist/0.3.2-review-5viqjK/runtime-final`, `plugins-final`, `release-final`. Other folders there are intermediate builds.
- NOT_RUN: Windows/Intel Mac execution, OpenCode v2, fresh Codex/Claude sessions, live provider transcription, remote CI and public directory submission. No existing global installation was replaced.

## Previous: 0.3.1 tool-first HTML support

- Implemented HTML/HTM conversion in the product engine, including Markdown tables, separately preserved original photos, English asset filenames and explicit optional transcription.
- Added bounded offline `prepare` / MCP `prepare_documents` / OpenCode `tokensaver_docs_prepare`, with tool-first skills. Models no longer need to write converters or read raw HTML to use this workflow.
- HTML structure is cached; local images are checked for changes, saved outputs are preserved and cached image transcripts can upgrade a previously untranscribed document without automatic external calls.
- OpenCode v1 native `read` of embedded-image HTML is redirected to prepared Markdown with a 40-line cap. This hook does not cover shell/other host tools and is not a complete sandbox.
- PASS: current native executable + OpenCode hook/preparation tests; 97 passed, one Windows-only test NOT_RUN (98 total).
- PASS: five user HTML documents processed by the product, with 35 byte-identical images, 21 Markdown tables, 864 normalized text fragments in order, English image filenames and zero transcription calls. Repeated preparation reused all five outputs. Results: `qa/html-product-jBpRjT/` (private/ignored).
- PASS: official OpenCode CLI 1.19.5 with OpenRouter `nvidia/nemotron-3.5-lightning:free` used the plugin preparation tool once on a synthetic HTML fixture. No raw read/write/edit event occurred. The model also used a file-discovery shell command; this is one consumer check, not a guarantee for all models/hosts.
- Current packages: `dist/0.3.1-g1g0Cx/runtime-release`, `plugins-release`, `release`. Earlier folders in that directory are intermediate builds.
- NOT_RUN: Windows/Intel Mac actual execution, OpenCode v2 compatibility, remote CI, official registrations, new real vision transcription, public publication and automatic replacement of existing global installations.

Earlier release-readiness records follow.

## Latest: GitHub Releases readiness

- Distribution: GitHub source plus versioned Releases; no server and no required PyPI/npm publication.
- PDFium is bundled, replacing the external Poppler/pdftoppm dependency. PDFium and its dependency license texts accompany the executable and plugin bundles.
- Installers verify requested/package/runtime version agreement. Failed host registration restores the previous marketplace catalog; first-install failure removes the newly written catalog.
- Native builds are manual. The draft-release workflow builds macOS arm64/x64 and Windows x64, verifies all nine archives and creates a draft prerelease only. It has not been run remotely.
- Release archive verification checks version/platform, per-file hashes, duplicate/unsafe entries and completeness, and creates a combined checksum list.
- PASS: 90 tests; NOT_RUN: one Windows-native installer test (91 total, one skipped) with the rebuilt macOS arm64 executable.
- PASS: no-external-renderer scanned-PDF test, bundled local Word/Excel/PDF extraction, macOS release installer/reinstall with local download substitution, preserved cache sentinel, all three plugin integrity/notice checks, dependency check, shell syntax and YAML parsing.
- PASS: wheel/sdist build and archive inspection: new distribution guide/release helper included; QA, node_modules, environment files, work logs and internal plans excluded; PDFium dependency declared.
- Current local artifacts: `dist/release-ready-W03a1r/{runtime,plugins,release,python}`. Older `dist/0.3.0*` builds predate this change.
- User/maintainer installation and update guide: `docs/distribution.md`.
- NOT_RUN: Windows/Intel Mac actual use, remote CI, public release download, signed/notarized OS install, public GitHub/PyPI/npm posting or official directory submission.

Earlier validation records follow; their artifact paths refer to older builds.

## Implemented

- Common complete-result cache, media-unit cache and cross-output partial resume.
- Reuse after source path/model-setting changes; explicit refresh; original and edited-output preservation.
- Verifiable legacy result import; ambiguous legacy mappings block automatic retranscription.
- Per-source/per-unit process locks with bounded waits and integrity checks.
- One-call context, section/adjacent Word-paragraph evidence, full JSON response budget and explicit truncation/pending state.
- Bundled CPU Whisper build, pinned multilingual model catalog, consent/checksum/resume-aware model setup.
- Bundled OpenCode SDK, verified local native installer, stable Claude/Codex marketplace paths, managed OpenCode loader.
- Windows/macOS release installer source, versioned ZIP/checksum generation, wheel/sdist and CI configuration.
- English README, Korean guide, contribution/changelog and issue/PR templates.

## Validation actually run

- PASS: 74 automated tests including the built standalone executable.
- PASS: Python dependencies and diff whitespace checks; Claude manifest validation.
- PASS: macOS independent Word/Excel/PDF conversion and offline token-budgeted context.
- PASS: isolated Claude/Codex native installer registration and repeated installation; bundled OpenCode loader installation.
- PASS: actual OpenCode free model context call with correct refund deadline and exception. No general answer-accuracy guarantee.
- PASS: audio transcription with the bundled Whisper binary and no system Whisper on PATH; recognition accuracy requires separate review.
- PASS: real tiny-model download/checksum; existing verified small-model reuse.
- PASS: macOS install script with release download replaced by local release files.
- PASS: wheel/sdist file inspection excludes local QA, work logs, local plans, node_modules and environment files.
- Synthetic offline benchmark demonstrates one initial mock transcription and zero repeated calls. Text token comparison is not billed usage or a production savings claim.

## Artifacts

Local runtime, platform plugins, release ZIPs/checksums and Python distributions are under `dist/0.3.0/`.
They are not public releases. Older preview directories are retained.

## Not performed / external prerequisites

- Windows, Intel Mac and Linux actual installation or remote CI execution.
- Windows PowerShell execution and real GitHub-release download/install.
- New Claude/Codex paid-model sessions or paid APIs.
- GitHub/PyPI/npm publication, official directory submission, signing and OSS-program application.
- Cross-machine cache sharing is intentionally absent; the shared cache belongs to one local user.

Source changes are uncommitted. Existing source files, user settings, original documents and older artifacts are preserved.

## Subsequent code review

- Fixed false reuse when a PDF requests different visual pages, and reject old PDF cache entries that cannot prove the selected pages were transcribed.
- Exclude conflicting output files from context evidence and include existing Markdown files when searching a source folder.
- Verify output contents before saving a shared result so a concurrent user edit is not reused as an original transcript.
- Local Whisper now detects the spoken language automatically; existing cached transcripts remain reusable.
- PASS: 79 automated tests with the rebuilt macOS arm64 standalone executable; standalone folder-Markdown context and all three bundle checksum checks.
- PASS: a Korean sample and an English synthetic sample produced transcripts locally; this is not a general accuracy evaluation.
- New local runtime, plugin bundles and release archives: `dist/0.3.0-review-verified-eHXgpd/`. The earlier `dist/0.3.0/` artifacts predate these fixes.
- NOT_RUN in that earlier review: fresh Windows, Intel Mac and Linux verification, remote CI, and live provider integration tests. Its external `pdftoppm` requirement has since been removed by the latest PDFium bundle.
