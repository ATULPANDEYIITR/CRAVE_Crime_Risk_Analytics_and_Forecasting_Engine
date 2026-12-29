# Changelog

## [Unreleased]

### Added
- Dataset provenance manifest generation with SHA-256 source and schema fingerprints.
- Descriptive crime-category patterns by UTC weekday, hour, and month, including category-normalized cross-tab shares.
- Shared atomic JSON serialization for provenance and temporal-pattern reports.
- Rich terminal dashboard with summary cards, aggregate tables, forecast bands, pattern highlights, and terminal-aware status indicators.
- Self-contained offline HTML dashboard with responsive layout, searchable/sortable aggregate cells, an embedded SVG forecast chart, and category-composition bars.
- Accessible plain-text output and colour-free dashboard modes.
- UTC coverage, validated record count, CSV size, and runtime-version metadata.
- Atomic JSON manifest export and CLI support through --manifest-json.
- Provenance tests for determinism, source mutation, privacy exclusions, and CLI behaviour.
- Temporal analytics tests for aggregation reconciliation, UTC buckets, privacy exclusions, atomic exports, and CLI behaviour.
- Terminal UI and CLI tests for dashboard structure, colour modes, markup safety, progress fallback, and plain output.
- HTML report tests for content, search/sort interactions, untrusted-label escaping, privacy exclusions, atomic writing, and CLI path validation.


All notable project changes are recorded here. This project follows Semantic Versioning once public releases begin.

## [0.1.0] - 2026-12-22

### Added
- Installable Python package and crave command-line entry point.
- Strict incident schema and coordinate validation.
- UTC timestamp handling and stable geographic cell identifiers.
- Zero-filled daily history for baseline forecasting.
- Model input, fitted-state, and persistence checks.
- Expanded unit and CLI tests, CI, and a local Docker build.
- Architecture and responsible-use documentation.

### Changed
- Removed unused plotting dependencies from the runtime requirements.
- Updated README and ignore rules for the actual package layout.

### Notes
- Forecasts and geographic scores remain exploratory heuristics. This release is not validated for operational or individual-level decisions.
