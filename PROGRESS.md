# CRAVE engineering progress

**Updated:** 2026-12-22  
**Repository:** ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine  
**Default branch:** main  
**Current branch head before this progress update:** 8af7ac6ab2811267d4ad5cfad660c9a827af4153  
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


## Follow-up development (2026-12-28)

**Branch:** `feat/walk-forward-evaluation-2026-12-28`  
**Pull request:** [#4 - Add walk-forward forecast evaluation and dataset profiling](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/pull/4)

### Implemented

- Calendar-aligned dated-count forecasting with zero-incident dates preserved through the final training date.
- Expanding-window chronological backtesting with training data limited to the forecast origin.
- Comparison with last-day and trailing 14-day-mean baselines.
- MAE, RMSE, signed mean error, and WAPE diagnostics.
- Aggregate dataset profile and atomic JSON export without row-level incident identifiers.
- CLI options, expanded tests, CI smoke coverage, updated usage and responsible-use documentation.
- Follow-up roadmap for uncertainty, validation, reproducibility, and supply-chain quality.

### Follow-up commits

- `e901cb35cdd2ec79181db2b200cebfa916e6136c` - chronological forecasting backtesting.
- `e7b26e5ecfdb8dd980958be2309db4f0132e6a0a` - backtesting integration and aggregate profiles.
- `5d156d9ce7027e83902d95599b9af6aed728d7be` - documentation and CI smoke checks.
- `faf0468071710888e2502ffad9cd19ea5ff0234e` - explicit alignment check in backtesting.
- `a6d5a9d0f69abe2d5e227433c6ad56a15038e52b` - extended development roadmap.
- `56960c48176eeb53b789ebd7a2f1a9b4c0e316be` - replace deprecated timedelta construction.
- `fd06c01f02a41c85dc9ab1856fca83dccc952bbf` - standard-library import ordering.

### CI verification status

- The first PR run caught Ruff B905 for an implicit `zip()` alignment assumption. This was fixed with `strict=True`.
- The next run passed audit, lint, 52 tests, standard and extended CLI checks, and package builds on Python 3.10, 3.11, 3.12, and 3.13.
- The Python 3.12 and 3.13 runs reported NumPy timedelta deprecation warnings. Forecast arithmetic and test-fixture date arithmetic have been changed to use standard-library `datetime.timedelta`; a fresh run is required to confirm the warnings are gone.
- Container verification was still queued at the time of this update. Do not treat it as passed until the final workflow run reports success.

### Remaining release state

PR #4 remains open and unmerged. The default branch and existing release tags have not been modified. The implementation is not yet considered fully verified until the final code and container workflow completes successfully.


## Final source validation update (2026-12-28)

**Validated source commit:** `fd06c01f02a41c85dc9ab1856fca83dccc952bbf`  
**GitHub Actions run:** [52221704672](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/actions/runs/52221704672)

- Python 3.10, 3.11, 3.12, and 3.13 jobs all completed successfully.
- Each version reported 52 passing tests.
- Ruff passed on each version.
- Production dependency audits reported no known vulnerabilities.
- Standard CLI and backtesting/profile CLI smoke tests passed.
- Source and wheel distributions built successfully.
- The NumPy timedelta deprecation warnings seen in the earlier run no longer appeared in the four final matrix logs.
- The final run's container job remained queued when this entry was recorded. The earlier full workflow run [52221439958](https://github.com/ATULPANDEYIITR/CRAVE_Crime_Risk_Analytics_and_Forecasting_Engine/actions/runs/52221439958) completed its Docker build and container smoke test successfully.

The current branch tip adds this progress-document update after the validated source commit; no application source changes were made after the validated source commit. PR #4 remains open and unmerged.
