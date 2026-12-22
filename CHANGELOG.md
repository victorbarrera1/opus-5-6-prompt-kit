# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [0.2.0] - 2026-12-22

### Added

- `check` also flags status messages forced on a schedule, such as "after every three tool calls", and points to the `progress-updates` snippet.
- A README section for people moving from Opus 5.5, with two new facts (F111, F115).

### Fixed

- The `check-ins` effect now uses the documented wording: the model became less likely to follow some system prompt and tool instructions.

## [0.1.0] - 2026-12-22

### Added

- Ten snippets from Prompting Claude Opus 5.6, each with its exact text, placement, measured effect, caveats and source.
- `opus-prompt-kit list`, `show`, `compose`, `relay` and `check`.
- `compose()`, `relay_message()` and `find_style_rules()` for use from Python.
- `facts.json`, `SOURCES.md` and `tools/verify_sources.py` to check every source.
- Issue and pull request templates, and a CI workflow that runs only when started by hand.

