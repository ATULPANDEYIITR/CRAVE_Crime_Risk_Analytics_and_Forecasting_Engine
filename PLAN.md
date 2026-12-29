# CRAVE production-readiness plan

## Project scope

CRAVE is a Python command-line and library prototype for analysing synthetic crime incident records. Its supported workflow is CSV validation, time and geographic feature engineering, geographic-cell aggregation, heuristic daily trend forecasting, and optional Random Forest regression through the Python API.

This plan keeps the project within that scope. It does not turn CRAVE into a live policing platform, person-level risk scorer, surveillance system, or cloud service. Sample data and examples must remain synthetic or otherwise demonstrably non-personal. Forecasts and cell scores are exploratory aggregates, not evidence of individual risk or grounds for enforcement decisions.

## Definition of done

- [x] Installable Python package with a documented CLI and module entry point.
- [x] Supported Python versions and declared dependency ranges.
- [x] Strict input validation for schema, identifiers, timestamps, coordinates, and crime labels.
- [x] Stable feature engineering and geographic aggregation with configurable cell precision.
- [x] Forecasts account for zero-incident days, reject invalid horizons, and describe their heuristic limitations.
- [x] Model training, prediction, evaluation, and persistence validate inputs and fitted state.
- [x] CLI validates arguments, reports actionable errors, and runs against the included synthetic dataset.
- [x] Unit and integration tests cover normal behaviour, malformed inputs, boundary cases, model persistence, and CLI execution.
- [x] CI passes dependency auditing, linting, tests, CLI smoke tests, and distribution builds on Python 3.10-3.13.
- [x] README, architecture, responsible-use, changelog, environment example, and ignore rules are current.
- [x] Container configuration builds and runs locally without requiring a paid service.
- [x] No secrets were added; no tests were weakened to obtain a passing result.
- [x] A clean GitHub Actions checkout can be installed, tested, built, and run through the documented workflow.
- [x] Original-state backup tag and verified release tag are created and resolve to the intended commits.

## Prioritised milestones

### P0 - Baseline and safeguards
Record the starting commit, preserve it on a backup reference, inspect repository contents and history, run the existing tests, and document the baseline. Do not alter the project's public purpose, repository visibility, or licence.

### P1 - Runtime correctness
Harden CSV and DataFrame validation, feature generation, geographic aggregation, forecasting, model lifecycle checks, and CLI argument handling. Keep output deterministic and errors actionable.

### P2 - Packaging and verification
Add standard Python packaging metadata and module/console entry points. Expand tests for validation, edge cases, model persistence, and CLI flows. Verify locally and on clean CI checkouts.

### P3 - CI and container execution
Add GitHub Actions for lint, production dependency audit, tests, distribution builds, and a local container build/run. Add Dependabot updates. Do not provision hosted infrastructure or incur costs.

### P4 - Documentation and release readiness
Update README, architecture and responsible-use documentation, changelog, ignore rules, and environment example. Record final verification. Create backup and release tags after successful checks.

## Final verification

- Final code/documentation commit: `ecb916bf0bbbee98651ec3b94e8998afff6694f9`.
- Final code CI: [GitHub Actions run 51083235692](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/actions/runs/51083235692), completed successfully on 2026-12-22.
- Python 3.10, 3.11, 3.12, and 3.13: production dependency audit, Ruff lint, 30 tests, bundled CSV CLI smoke test, wheel and source distribution builds all passed.
- Container: Docker image built and ran successfully; the CLI processed all 500 bundled sample records.
- Local Python 3.13 verification: 30 tests passed without warnings, package wheel built, compileall passed, and both CLI entry points reported version 0.1.0.
- The local environment could not clone github.com because outbound DNS was unavailable. GitHub Actions used a clean checkout and completed install, test, build, CLI, Docker build, and Docker run checks.
- Backup tag `backup-before-agent` was created and verified at original commit `ece74351a1dd0d4e1465c42e39b79d18bc791851`.
- Release tag `v0.1.0` was created and verified at commit `ecb916bf0bbbee98651ec3b94e8998afff6694f9`.
- Tag automation: [GitHub Actions run 51087654802](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/actions/runs/51087654802), completed successfully. The automation only runs when its own workflow file is pushed to main, checks existing targets, and refuses to overwrite mismatched tags.
- The tag workflow has `contents: write` permission scoped to that one job. The regular CI workflow remains read-only.

## Decisions and remaining limitations

- Preserve repository visibility and the existing licence.
- Keep CRAVE as a synthetic-data research/engineering CLI and library. Do not introduce person-level scoring, live surveillance, or operational policing features.
- No paid infrastructure or hosted deployment is required for this CLI project; Docker is the local execution path.
- The original starting commit is preserved by both the backup branch and annotated backup tag.
- The release is represented by the annotated `v0.1.0` Git tag. A separate GitHub Releases page was not published because the requested operation was to tag the release and no release-publishing action is needed.
- GitHub branch-protection details could not be read because the integration returned 403 on that endpoint; no repository rulesets were returned. Fast-forward pushes to main succeeded without force-pushing.


## Follow-up roadmap and provenance milestone (2026-12-29)

### Completed on an isolated development branch

- [x] Add a path-free dataset manifest with SHA-256 source and schema fingerprints.
- [x] Record CSV byte size, validated row count, column schema, UTC coverage, and runtime versions.
- [x] Detect source changes during manifest generation and reject a source that no longer matches the DataFrame used for analysis.
- [x] Write JSON manifests atomically and reject non-finite JSON values.
- [x] Add CLI export, privacy safeguards, tests, and CI smoke coverage.
- [x] Confirm the GitHub Actions result for the pull request before considering this milestone verified.

### Next prioritized opportunities

1. Horizon-specific error scorecards for each forecast lead time.
2. Residual distribution and signed-error diagnostics by forecast horizon.
3. Seasonal-naive baselines that compare like weekdays without adding holiday assumptions.
4. Sensitivity reports for the trend lookback window and grid precision.
5. A target-definition contract for optional supervised models, including target provenance and leakage checks.
6. A chronological train/test evaluation helper for caller-supplied regression targets.
7. Geographic holdout evaluation when research design and sample size justify it.
8. Model-card sidecars containing feature schema, target definition, training window, and evaluation scope.
9. Model feature-distribution drift reports using aggregate summaries.
10. Decomposition of heuristic cell scores into incident count, category diversity, and weekend components.
11. [x] Aggregate crime-category trends by weekday, hour, and month.
12. Structured CSV and JSON exports for aggregate cell and forecast tables.
13. Dataset schema versioning and explicit timestamp-policy compatibility checks.
14. Property-based tests for data validation and calendar edge cases.
15. Coverage reporting with a documented threshold and exclusions.
16. Input-volume, memory, and feature-generation benchmarks on synthetic datasets.
17. Static application security checks for Python source and configuration.
18. Software bill of materials generation and release artifact provenance.
19. Structured, privacy-conscious CLI logging with stable error codes.
20. Reproducible container builds and read-only filesystem verification.
21. Resource-limit guidance for large local datasets.
22. Documented adapters for licensed, non-personal datasets where the data contract is explicit.
23. Independent methodological review of representativeness, measurement bias, and uncertainty before making research claims.
24. A model and dataset retention policy for local research artifacts.
25. [x] Improve the terminal user experience with a structured dashboard, accessible output modes, and live status feedback.
26. [x] Add a self-contained offline HTML report with responsive layout, embedded chart, and client-side aggregate table interactions.

All future work remains within the aggregate research CLI/library scope. No person-level risk scoring, surveillance integrations, enforcement recommendations, live police feeds, or operational decision automation are part of this roadmap.


### Verified CI results (2026-12-29)

- Pull request: [#5](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/pull/5).
- Workflow: [CI run 52443672432](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/actions/runs/52443672432), completed successfully.
- Python 3.10: 40 tests passed; Ruff, production dependency audit, CLI smoke checks, and source/wheel builds passed.
- Python 3.11: 40 tests passed; Ruff, production dependency audit, CLI smoke checks, and source/wheel builds passed.
- Python 3.12: 40 tests passed; Ruff, production dependency audit, CLI smoke checks, and source/wheel builds passed.
- Python 3.13: 40 tests passed; Ruff, production dependency audit, CLI smoke checks, and source/wheel builds passed.
- All four production dependency audits reported no known vulnerabilities.
- The provenance CLI smoke test generated a JSON manifest and Python's JSON parser validated it.
- Docker image build and container smoke execution both passed.
- A local Git clone could not resolve github.com in the execution environment; the authoritative tests ran in clean GitHub Actions checkouts.


## Follow-up temporal analytics milestone (2026-12-29)

- [x] Add category totals and crime-category cross-tabs by UTC weekday, hour, and month.
- [x] Keep all seven weekdays, 24 hours, and 12 months visible in marginal summaries, including zero-volume buckets.
- [x] Include per-category shares in cross-tabs so categories with different total volumes can be compared descriptively.
- [x] Reconcile every cross-tab category total to the corresponding validated input category total.
- [x] Exclude incident identifiers, coordinates, and row-level records from reports.
- [x] Reuse a shared finite-number-safe atomic JSON writer.
- [x] Add `--patterns-json`, CLI collision protection, unit tests, documentation, and CI smoke verification.

The new summaries are descriptive only. They are not rates adjusted for population or reporting exposure, are not causal estimates, and must not be used to infer individual risk. Apply minimum-count suppression and access controls before sharing reports based on non-synthetic records.


## Follow-up terminal UI/UX milestone (2026-12-29)

- [x] Add a reusable Rich-based terminal presentation module.
- [x] Display dataset summary cards, aggregate-cell tables, forecast tables, and descriptive temporal-pattern highlights.
- [x] Apply consistent colour semantics to relative forecast bands and section hierarchy.
- [x] Show live status indicators only on interactive terminals.
- [x] Add `--no-color` and `--plain` modes for accessibility, logs, and scripted execution.
- [x] Render dataset-derived category labels as literal text instead of Rich markup.
- [x] Add unit and CLI tests for dashboard layout, ANSI output, fallback behaviour, and plain output.
- [x] Document terminal behaviour and add CI smoke checks for both accessible output modes.

The user interface is a local terminal dashboard. It is not a web frontend; no unrelated frontend framework or server was introduced. Colour and layout are presentation only and do not change analytical semantics.


## Follow-up offline HTML dashboard milestone (2026-12-29)

- [x] Add a self-contained responsive HTML report export through `--html-report`.
- [x] Display summary metrics, aggregate geographic cells, daily forecast chart/table, and category-composition bars.
- [x] Add client-side search and sortable aggregate-cell columns using native browser JavaScript.
- [x] Embed CSS, JavaScript, and SVG; do not use CDNs, external fonts, remote scripts, or a web server.
- [x] Escape dataset-derived text and exclude incident identifiers and row-level records.
- [x] Add Content Security Policy metadata and atomic UTF-8 file writing.
- [x] Validate report-path collisions against the input CSV and other report outputs.
- [x] Add HTML unit/CLI tests and a CI smoke check.

The report is a local presentation of aggregates, not a new web service or operational decision interface. Saved HTML reports remain sensitive derived artifacts when built from non-synthetic data.
