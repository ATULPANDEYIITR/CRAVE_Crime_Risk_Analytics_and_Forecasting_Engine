# Changelog

All notable project changes are recorded here. This project follows Semantic Versioning once public releases begin.

## [Unreleased]

### Added
- Calendar-aligned rolling-origin backtesting for the daily trend baseline.
- Last-day and recent 14-day-mean comparison baselines with MAE, RMSE, signed error, and WAPE.
- Aggregate dataset profiling with temporal coverage, category composition, daily-volume summaries, and rounded spatial-cell diagnostics.
- Atomic JSON export for aggregate dataset profiles.
- CLI options for historical backtesting and profile export, with regression tests.

### Changed
- Refactored daily forecasting to accept dated count series so backtesting correctly honours zero-incident origin dates.
- Expanded README, architecture, responsible-use, and CI smoke-test documentation for the new workflows.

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
