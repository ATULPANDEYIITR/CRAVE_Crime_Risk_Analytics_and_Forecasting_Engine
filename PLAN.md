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


## Follow-up development roadmap (2026-12-28)

### Scope guardrails

CRAVE remains an aggregate research and engineering CLI/library. The roadmap does not require a database, REST service, frontend, live police feed, person-level scoring, surveillance integration, or paid cloud deployment. Any future expansion must retain the project's responsible-use restrictions.

### Implemented in follow-up PR #4

- [x] Calendar-aligned daily-count forecasting shared by standard forecast and backtesting paths.
- [x] Expanding-window chronological rolling-origin backtesting with zero-count calendar days retained.
- [x] Comparison with last-day and trailing 14-day-mean naïve baselines.
- [x] MAE, RMSE, signed mean error, and WAPE metrics.
- [x] Aggregate dataset profile with temporal coverage, category composition, rounded-cell counts, coordinate bounds, and daily-volume summaries.
- [x] Atomic JSON profile export without incident identifiers or row-level records.
- [x] CLI integration, unit/integration tests, CI smoke workflow, and updated responsible-use documentation.

### Further prioritized opportunities

1. Horizon-specific error analysis and baseline performance reports.
2. Forecast residual analysis and empirical uncertainty intervals.
3. Configurable trend lookback windows with sensitivity analysis.
4. Temporal train/test evaluation for the optional Random Forest wrapper.
5. Geographic holdout evaluation where the selected target and data support it.
6. Dataset provenance manifests and stable content fingerprints.
7. Model metadata sidecars recording feature schema, parameters, versions, and training window.
8. Model artifact compatibility validation and safer persistence formats.
9. Aggregate crime-category trends by weekday, hour, and month.
10. Decomposition of heuristic cell scores into their count, diversity, and weekend components.
11. Geographic grid precision sensitivity reporting.
12. Structured JSON/CSV exports for cell and forecast tables.
13. Dataset schema versioning and explicit timestamp policy tests.
14. Input-volume and feature-generation benchmarks.
15. Property-based validation tests for identifiers, dates, and coordinates.
16. Coverage reporting with a justified quality threshold.
17. Static security analysis for Python source and dependency metadata.
18. SBOM generation and release provenance.
19. Structured logging for batch execution and diagnostics.
20. Container reproducibility, read-only filesystem checks, and runtime resource limits.
21. Optional data adapters for documented, licensed, non-personal public datasets.
22. Independent review of data representativeness, uncertainty, and fairness limitations before any real-world research claim.

### Completion policy

A roadmap item is complete only after implementation, relevant automated tests, documentation, and a verified GitHub Actions result. Forecasting metrics or aggregate profiles do not by themselves validate the analytical method for operational use.
