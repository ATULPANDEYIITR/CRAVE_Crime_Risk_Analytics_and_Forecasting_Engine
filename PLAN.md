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
- [ ] The requested backup/release tag is created after verification. The connected GitHub actions do not expose tag creation; the original commit is preserved on the backup-before-agent branch instead.

## Prioritised milestones

### P0 - Baseline and safeguards
Record the starting commit, preserve it on a backup reference, inspect repository contents and history, run the existing tests, and document the baseline. Do not alter the project's public purpose, repository visibility, or licence.

### P1 - Runtime correctness
Harden CSV and DataFrame validation, feature generation, geographic aggregation, forecasting, model lifecycle checks, and CLI argument handling. Keep output deterministic and errors actionable.

### P2 - Packaging and verification
Add standard Python packaging metadata and module/console entry points. Expand tests for validation, edge cases, model persistence, and CLI flows. Verify locally and on a clean CI checkout.

### P3 - CI and container execution
Add GitHub Actions for lint, production dependency audit, tests, distribution builds, and a local container build/run. Add Dependabot updates. Do not provision hosted infrastructure or incur costs.

### P4 - Documentation and release readiness
Update README, architecture and responsible-use documentation, changelog, ignore rules, and environment example. Record final verification. Create a tag/release only if checks pass and tag-creation tooling is available.

## Final verification

- Final workflow: [GitHub Actions run 51082569626](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/actions/runs/51082569626), completed successfully on 2026-12-22.
- Python 3.10, 3.11, 3.12, and 3.13: dependency audit, Ruff lint, 30 tests, bundled CSV CLI smoke test, wheel and source distribution build all passed.
- Container: Docker image built and ran successfully; the CLI processed all 500 bundled sample records.
- Local Python 3.13 verification: 30 tests passed without warnings, package wheel built, compileall passed, and both CLI entry points reported version 0.1.0.
- The local environment could not clone github.com because outbound DNS was unavailable. GitHub Actions used a clean checkout and completed install, test, build, CLI, Docker build, and Docker run checks.
- No hosted application deployment or live URL applies: CRAVE is a local CLI, not a network service. No paid hosting was created.

## Decisions and remaining limitation

- Preserve the repository visibility and existing licence.
- Keep CRAVE as a synthetic-data research/engineering CLI and library. Do not introduce person-level scoring, live surveillance, or operational policing features.
- The original commit `ece74351a1dd0d4e1465c42e39b79d18bc791851` is preserved on `backup-before-agent`. A tag with the same name was not created because no tag-creation action is available through the connected GitHub integration.
- The final CI run is green. The connected integration also does not expose release creation. No live deployment is appropriate for this CLI project.
- GitHub branch-protection details returned 403 to the available read action, and no repository rulesets were returned. Fast-forward pushes to `main` succeeded without force-pushing.
