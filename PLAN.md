# CRAVE production-readiness plan

## Project scope

CRAVE is a Python command-line and library prototype for analysing synthetic crime incident records. Its supported workflow is CSV validation, time and geographic feature engineering, geographic-cell aggregation, heuristic daily trend forecasting, and optional Random Forest regression through the Python API.

This plan keeps the project within that scope. It does not turn CRAVE into a live policing platform, person-level risk scorer, surveillance system, or cloud service. Sample data and examples must remain synthetic or otherwise demonstrably non-personal. Forecasts and cell scores are exploratory aggregates, not evidence of individual risk or grounds for enforcement decisions.

## Definition of done

- [x] Installable Python package with a documented CLI and module entry point.
- [x] Reproducible dependency ranges and supported Python versions.
- [x] Strict input validation for schema, identifiers, timestamps, coordinates, and crime labels.
- [x] Stable feature engineering and geographic aggregation with configurable cell precision.
- [x] Forecasts account for zero-incident days, reject invalid horizons, and describe their heuristic limitations.
- [x] Model training, prediction, evaluation, and persistence validate inputs and fitted state.
- [x] CLI validates arguments, reports actionable errors, and runs against the included synthetic dataset.
- [x] Unit and integration tests cover normal behaviour, malformed inputs, boundary cases, model persistence, and CLI execution.
- [ ] CI completes linting, tests, dependency audit, package build, and container build successfully.
- [x] README, architecture, responsible-use, changelog, environment example, and ignore rules are current.
- [x] Container configuration provides a reproducible local execution path without requiring a paid service.
- [x] No secrets were added; no tests were weakened to obtain a passing result.
- [ ] A fresh clone can be installed, tested, built, and run by following only the README.
- [ ] A release is tagged only after all checks pass and tag-creation tooling is available.

## Prioritised milestones

### P0 - Baseline and safeguards
Record the starting commit, preserve it on a backup reference, inspect repository contents and history, run the existing tests, and document the baseline. Do not alter the project's public purpose, repository visibility, or licence.

### P1 - Runtime correctness
Harden CSV and DataFrame validation, feature generation, geographic aggregation, forecasting, model lifecycle checks, and CLI argument handling. Keep output deterministic and errors actionable.

### P2 - Packaging and verification
Add standard Python packaging metadata and module/console entry points. Expand tests for validation, edge cases, model persistence, and CLI flows. Verify locally where possible.

### P3 - CI and container execution
Add GitHub Actions for lint, dependency audit, tests, and wheel/sdist build. Add a minimal Docker image for local CLI execution. Do not provision hosted infrastructure or incur costs.

### P4 - Documentation and release readiness
Rewrite the README for the actual application, document architecture and responsible use, update changelog and ignore rules, add a no-secrets environment template, and perform the strongest fresh-install verification the available runtime permits. Tag a release only after all acceptance checks pass and tag-creation tooling is available.

## Acceptance principles

- Prefer explicit validation over silent coercion.
- Never claim predictive or operational validity from synthetic demonstration data.
- Do not expose personal or sensitive location data in logs or examples.
- Use least-privilege CI permissions and maintained action versions.
- Report blocked checks accurately; an unavailable network or credential is not a passing test.
