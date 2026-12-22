# CRAVE engineering progress

**Updated:** 2026-12-22  
**Target branch:** main  
**Original commit:** ece74351a1dd0d4e1465c42e39b79d18bc791851  
**Plan commit:** d593192439a40a76c44afd97308a9fc6260cb1c8

## Completed

- [x] Confirmed repository identity and GitHub access. The connected account is the repository owner and GitHub reports admin and push permissions.
- [x] Confirmed default branch is main.
- [x] Created backup branch backup-before-agent at the original commit before changing main.
- [x] Inspected root tree, README, requirements, CLI, source modules, tests, sample dataset, commit history, issue list, pull request list, release list, and current commit status.
- [x] Recorded baseline: five existing tests pass with python -m pytest -q on a local reconstruction of the original source. The standalone pytest -q launcher failed to resolve the original source namespace in this runner.
- [x] Audited the repository's actual sample CSV through the GitHub file API: 500 rows, all five required columns, no blank cells, duplicate identifiers, invalid timestamps, or out-of-range coordinates.
- [x] Added PLAN.md and this progress record.
- [x] Added installable packaging metadata, crave console command, python -m crave, and a compatibility main.py entry point.
- [x] Hardened schema validation for missing fields, empty/duplicate IDs, invalid timestamps, non-numeric/non-finite/out-of-range coordinates, and empty/non-string crime labels.
- [x] Normalised timestamps to UTC, made geographic cell precision configurable, and filled missing calendar dates with zero incidents for the forecast baseline.
- [x] Added model target/feature checks, fitted-state checks, trusted-file warning, and persistence coverage.
- [x] Expanded automated coverage from 5 to 30 tests. Local result on Python 3.13: 30 passed with no warnings.
- [x] Built a wheel locally with python -m pip wheel . --no-deps --no-build-isolation.
- [x] Added least-privilege GitHub Actions CI for Python 3.10-3.13, dependency auditing, lint, tests, bundled-data CLI smoke test, distribution build, and local Docker image build.
- [x] Added Dependabot configuration for Python dependencies, GitHub Actions, and Docker base images.
- [x] Added a non-root Docker image, .dockerignore, .env.example, architecture and responsible-use documentation, updated README, changelog, and ignore rules.
- [x] Ran a local CLI smoke test using sample rows from the repository dataset.

## Verification results and environment limits

- Local test suite: 30 passed on Python 3.13.
- Local package installation: editable install passed with the already-installed runtime dependencies.
- Local distribution: wheel build passed.
- Local syntax check: python -m compileall -q src tests main.py passed.
- Local python -m crave --version: passed (CRAVE 0.1.0).
- Local CLI smoke test: passed using seven rows from the repository sample CSV.
- Local pip check reports a pre-existing environment conflict unrelated to CRAVE (moviepy requires Pillow below 12, but the shared runner has Pillow 12.3.0).
- Ruff, pip-audit, and Docker are not installed in the shared runner, and outbound DNS/package downloads are unavailable. The GitHub Actions workflow installs and runs these checks on GitHub-hosted runners; their result is pending.
- A local git clone could not resolve github.com. Repository changes are being pushed through the connected GitHub integration.

## Decisions and constraints

- Keep CRAVE as a synthetic-data research/engineering CLI and Python library. Do not introduce person-level scoring, live surveillance, or operational policing features.
- Preserve the existing repository visibility and licence.
- No paid infrastructure or hosted deployment is required for this CLI project; provide a local container execution path instead.
- The GitHub integration offers file/tree/commit operations but no dedicated tag-creation action. The starting commit is preserved on a backup branch; the requested tag remains blocked by tool capability.
- Branch-protection status could not be read because the GitHub integration returned 403 for that endpoint; no rulesets were returned.

## Pending

- [ ] Publish the implementation commit to main after reviewing the generated Git diff and checking for secrets.
- [ ] Verify GitHub Actions results and fix any failures without weakening checks.
- [ ] Perform a fresh clone/install/test/build/run from README instructions when network access permits.
- [ ] Build and run the Docker image on a runner with Docker available.
- [ ] Create a release tag only if CI passes, fresh-install verification is complete, and tag creation is available.

## Next steps

Review the staged GitHub tree/commit diff, check the changed content for secrets and accidental data changes, then fast-forward main. Inspect CI runs and update this file with the actual result.
