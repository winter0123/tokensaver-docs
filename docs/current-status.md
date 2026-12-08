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

