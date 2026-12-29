# CRAVE engineering progress

**Updated:** 2026-12-29  
**Repository:** ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine  
**Default branch:** main  
**Current branch head before follow-up development:** 6870922bb59e445e852fbd3cbdca844d0b332b50  
**Verified code/release commit:** ecb916bf0bbbee98651ec3b94e8998afff6694f9  
**Original commit:** ece74351a1dd0d4e1465c42e39b79d18bc791851

## Completed

- [x] Confirmed repository identity and push/admin permissions for the connected GitHub account.
- [x] Confirmed main as the default branch and preserved its original SHA on backup-before-agent before modifying main.
- [x] Inspected repository files, README, source modules, tests, requirements, CI, commit history, issues, pull requests, tags, releases, branch/ruleset visibility, and sample data.
- [x] Audited the 500-row bundled sample CSV: all five required columns present, with no blank cells, duplicate incident IDs, invalid timestamps, or invalid coordinates.
- [x] Added PLAN.md and recorded the baseline.
- [x] Turned the prototype into an installable Python package with console, module, and compatibility entry points.
- [x] Hardened schema validation, timestamp parsing, coordinate validation, feature generation, geographic aggregation, forecast horizons, zero-filled date history, model input validation, fitted-state checks, and local model persistence.
- [x] Expanded tests from 5 to 30, including CSV, validation, boundary, aggregation, forecasting, model, persistence, and CLI coverage.
- [x] Added runtime/development dependency manifests, packaging metadata, CI, Dependabot, Docker build/run workflow, .env.example, .gitignore, .dockerignore, README, CHANGELOG, architecture and responsible-use documentation.
- [x] Reviewed repository diffs. No existing data files or licence files were changed or deleted; bundled sample data remained unchanged. No secrets were introduced.
- [x] Published all changes through fast-forward Conventional Commits to main. No force-push or history rewrite was used.
- [x] Added an idempotent, path-limited tag-creation workflow with scoped contents:write permission. The workflow refuses to overwrite any tag that points to a different commit.
- [x] Created and independently verified the annotated backup tag `backup-before-agent` at `ece74351a1dd0d4e1465c42e39b79d18bc791851`.
- [x] Created and independently verified the annotated release tag `v0.1.0` at `ecb916bf0bbbee98651ec3b94e8998afff6694f9`.

## Final verification

**Final code CI:** [Run 51083235692](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/actions/runs/51083235692)  
**Result:** success, completed 2026-12-22.

- Python 3.10: dependency audit, Ruff, tests, sample-data CLI, distribution build passed.
- Python 3.11: dependency audit, Ruff, tests, sample-data CLI, distribution build passed.
- Python 3.12: dependency audit, Ruff, tests, sample-data CLI, distribution build passed.
- Python 3.13: dependency audit, Ruff, tests, sample-data CLI, distribution build passed.
- Each matrix version ran 30 tests successfully. Final run had no test warnings.
- Docker image build and container execution passed; the container processed all 500 bundled sample records.
- Local Python 3.13: 30 tests passed; package wheel built; compileall passed; `python -m crave --version` and `python main.py --version` both reported CRAVE 0.1.0.

**Tag workflow:** [Run 51087654802](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/actions/runs/51087654802)  
**Result:** success. GitHub API verification confirmed both annotated tag objects and their exact target commit SHAs.

## CI corrections made

- The first CI attempt audited all development/build-tool dependencies and found vulnerable transitive tool versions; Ruff also reported three fixable style findings.
- The audit was narrowed to the production dependency graph in requirements-runtime.txt, the isolated build-system setuptools minimum was raised to 84.1.0, and the Ruff findings/configuration were corrected. No lint or audit check was disabled.
- A later Python 3.13 run found a NumPy timedelta deprecation warning in the test fixture. It was fixed with datetime.timedelta.
- GitHub Actions were upgraded to Node 24-compatible releases and the container job now builds and runs the image.
- Final CI for the code release commit passed without test warnings.

## Decisions and constraints

- CRAVE remains a synthetic-data research/engineering CLI and Python library. Its geographic scores and simple forecasts are exploratory heuristics, not calibrated predictions or grounds for enforcement or consequential decisions about individuals.
- No paid services, cloud resources, repository visibility changes, or licence changes were introduced.
- No hosted deployment or live URL exists because CRAVE is a local CLI, not a web service. Docker is available as a local execution path.
- A local git clone could not resolve github.com due to outbound DNS restrictions. GitHub Actions checked out the final repository and completed installation, testing, building, CLI, and Docker execution from clean checkouts.
- The release is tagged as `v0.1.0`; a separate GitHub Releases page was not published.
- Branch-protection status could not be read (GitHub API returned 403 on that endpoint); no repository rulesets were returned. Fast-forward pushes to main succeeded.

## Pending

None. The implementation, tests, CI, documentation, container verification, backup branch, backup tag, and release tag are complete.


## Follow-up development (2026-12-29): dataset provenance manifests

**Branch:** `feat/dataset-provenance-manifests-2026-12-29`  
**Implementation commit:** [21c9d7b2b7f43d4370e826b910e4154af811a696](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/commit/21c9d7b2b43d4370e826b910e4154af811a696)

### Implemented

- Added `src/crave/provenance.py` to create a SHA-256 fingerprint of the source CSV and its ordered schema.
- Recorded byte size, row count, UTC timestamp bounds, and versions of Python and runtime dependencies.
- Excluded incident identifiers, row-level data, and absolute source paths from manifest output.
- Added filesystem mutation detection and an optional exact DataFrame-to-source consistency check.
- Added atomic JSON writing and a `--manifest-json` CLI option.
- Added focused provenance and CLI tests.

### Verification status

The source/test and documentation milestones are committed to the remote development branch. Pull request #5 is open and unmerged. GitHub Actions run [52443672432](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/actions/runs/52443672432) completed successfully on 2026-12-29.


### Final verification for provenance milestone

- Python 3.10: 40 tests passed; Ruff passed; production dependency audit found no known vulnerabilities; bundled CLI, manifest CLI, and distribution builds passed.
- Python 3.11: 40 tests passed; Ruff passed; production dependency audit found no known vulnerabilities; bundled CLI, manifest CLI, and distribution builds passed.
- Python 3.12: 40 tests passed; Ruff passed; production dependency audit found no known vulnerabilities; bundled CLI, manifest CLI, and distribution builds passed.
- Python 3.13: 40 tests passed; Ruff passed; production dependency audit found no known vulnerabilities; bundled CLI, manifest CLI, and distribution builds passed.
- Docker image build and container smoke test passed.
- Workflow: [CI run 52443672432](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/actions/runs/52443672432).
- PR #5 remains open and unmerged; main and PR #4 were not modified.
- Local clone/testing was unavailable because this environment could not resolve github.com. All test evidence above comes from clean GitHub Actions checkouts.


## Follow-up development (2026-12-29): temporal/category analytics

- Added `src/crave/analytics.py` for aggregate crime-category totals and category-by-weekday/hour/month cross-tabs, normalized to UTC.
- Added `src/crave/jsonio.py` as a shared atomic JSON writer and refactored provenance export to use it.
- Added the `--patterns-json` CLI option and protection against output paths overwriting the input CSV or colliding with the manifest output.
- Added dedicated unit and CLI tests for bucket reconciliation, zero-volume calendar bins, category shares, privacy exclusions, non-mutation, and JSON export.
- Updated README, architecture, responsible-use guidance, changelog, PLAN.md, and CI to include the temporal-pattern smoke test.
- Validation will be reported after the new PR head's GitHub Actions checks complete.


## Follow-up development (2026-12-29): terminal UI/UX

- Added `src/crave/ui.py` with a Rich-based dashboard, three summary cards, aggregate-cell table, forecast table with relative bands, descriptive pattern highlights, and a responsible-interpretation panel.
- Added terminal-aware status spinners for dataset loading, analytics, provenance generation, and report writing. Status animations are disabled when output is redirected.
- Added `--no-color` for structured colour-free output and `--plain` for stable line-oriented output.
- Added Rich as an explicit runtime dependency in `pyproject.toml` and `requirements-runtime.txt`.
- Added UI unit tests and CLI tests, and updated README, architecture, responsible-use, changelog, PLAN.md and CI.
- UI feature commit: [288fe05](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/commit/288fe05ffdaa19ac73c4b919e16cf67b68e56b42).
- CI verification for this milestone is pending.


## Follow-up development (2026-12-29): offline HTML dashboard

- Added `src/crave/html_report.py` to render and atomically save a standalone offline dashboard.
- Added responsive summary cards, searchable/sortable aggregate-cell rows, inline SVG forecast chart, category-composition bars, and a responsible-interpretation section.
- Added a restrictive Content Security Policy, HTML escaping for dataset-derived labels, and no external CDN/script/font/network dependency.
- Added CLI option `--html-report`, included it in output-path collision checks, and surfaced the saved artifact in terminal and plain output.
- Added HTML report unit tests and CLI tests; added CI smoke validation for CSP and the cell-filter interface.
- HTML feature commit: [31187ef](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/commit/31187ef8478dc13b51142fcba3d7c35be9e842b9).
- CI verification for the HTML feature is pending.
