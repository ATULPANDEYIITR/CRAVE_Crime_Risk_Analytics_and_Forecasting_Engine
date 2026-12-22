# CRAVE engineering progress

**Updated:** 2026-12-22  
**Target branch:** main  
**Original commit:** ece74351a1dd0d4e1465c42e39b79d18bc791851  
**Plan commit:** d593192439a40a76c44afd97308a9fc6260cb1c8  
**Core implementation:** e64bc2a86baa2b53dd126923d8bd3af0470bba28  
**CI corrections:** 209bfc9321a4507e2ad42029a535710783e97bad, 0c70579e87ca10cc55cd57729987a0722e6e2f79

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
- [x] Expanded automated coverage from 5 to 30 tests. Local result on Python 3.13: 30 passed.
- [x] Built a wheel locally with python -m pip wheel . --no-deps --no-build-isolation.
- [x] Added least-privilege GitHub Actions CI for Python 3.10-3.13, production dependency auditing, lint, tests, bundled-data CLI smoke test, distribution build, and Docker build/run smoke tests.
- [x] Added Dependabot configuration for Python dependencies, GitHub Actions, and Docker base images.
- [x] Added a non-root Docker image, .dockerignore, .env.example, architecture and responsible-use documentation, updated README, changelog, and ignore rules.
- [x] Reviewed the pushed implementation diff. The sample CSV was unchanged; no existing files were deleted or secrets introduced.
- [x] Published implementation and follow-up CI fixes to main through fast-forward commits.

## Verification results and CI findings

- Local test suite after the final test-fixture correction: 30 passed on Python 3.13.
- Local package installation: editable install passed with already-installed runtime dependencies.
- Local distribution: wheel build passed.
- Local syntax check: python -m compileall -q src tests main.py passed.
- Local python -m crave --version and python main.py --version: both passed (CRAVE 0.1.0).
- Local CLI smoke test: passed using rows from the repository sample CSV.
- First GitHub Actions run (51081000612) exposed vulnerable transitive development/build-tool dependencies in the broad environment audit and three Ruff findings. Those were fixed by auditing the runtime dependency graph separately, raising the setuptools build-system floor, and correcting Ruff import/annotation issues.
- Corrected GitHub Actions run (51081955880): all four Python matrix jobs (3.10, 3.11, 3.12, 3.13) passed production dependency audit, Ruff, tests, bundled-data CLI smoke test, and distribution build.
- The Python 3.13 job reported 30 passed and one NumPy timedelta deprecation warning in the test fixture. The test now uses datetime.timedelta; the workflow now uses current Node 24-compatible action releases and runs the built Docker image as a smoke test. The newest workflow run is pending.
- Local pip check reports a pre-existing shared-runner conflict unrelated to CRAVE (moviepy requires Pillow below 12, but the shared runner has Pillow 12.3.0).
- Ruff, pip-audit and Docker are not available locally, and the local runtime has no outbound DNS. GitHub Actions is the verification route for lint, dependency audit, and container execution.
- A local git clone could not resolve github.com. GitHub Actions checks out a clean copy of the committed repository and runs installation/build/tests from it.

## Decisions and constraints

- Keep CRAVE as a synthetic-data research/engineering CLI and Python library. Do not introduce person-level scoring, live surveillance, or operational policing features.
- Preserve the existing repository visibility and licence.
- No paid infrastructure or hosted deployment is required for this CLI project; provide a local container execution path instead.
- The GitHub integration offers file/tree/commit operations but no dedicated tag-creation action. The starting commit is preserved on the backup branch; the requested backup tag remains blocked by tool capability.
- Branch-protection status could not be read because the GitHub integration returned 403 for that endpoint; no rulesets were returned.

## Pending

- [ ] Verify the newest CI run including Docker image execution.
- [ ] Create a release tag only if CI passes and tag creation is available.

## Next steps

Record the newest CI run result and final acceptance status. Do not claim a public deployment or release tag; neither is configured or available for this CLI project through the connected actions.
