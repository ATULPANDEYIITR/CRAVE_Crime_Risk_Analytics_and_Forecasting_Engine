# CRAVE engineering progress

**Updated:** 2026-12-22  
**Target branch:** `main`  
**Original commit:** `ece74351a1dd0d4e1465c42e39b79d18bc791851`

## Completed

- [x] Confirmed repository identity and GitHub access. The connected account is the repository owner and GitHub reports admin and push permissions.
- [x] Confirmed default branch is `main`.
- [x] Created backup branch `backup-before-agent` at the original commit before changing `main`.
- [x] Inspected root tree, README, requirements, CLI, source modules, tests, sample dataset metadata, commit history, issue list, pull request list, and current commit status.
- [x] Recorded baseline: five existing tests pass with `python -m pytest -q` on a local reconstruction of the source. The standalone `pytest -q` launcher failed to resolve the source namespace in this runner.
- [x] Confirmed there are no current workflow runs, issues, pull requests, or repository rulesets returned by the accessible GitHub API.
- [x] Added this plan and progress record.

## Baseline findings

- The default branch is a small Python prototype with five source modules, one test module, a CSV sample, and a minimal README.
- `main.py` is only an initialization placeholder; the functional CLI lives in `src/crave/cli.py`.
- The project has no packaging metadata, no documented console entry point, no CI workflow, and no container configuration.
- Dependencies are unpinned; `matplotlib` and `seaborn` are listed but are not imported by the current source.
- Input validation does not yet enforce coordinate ranges, finite numeric values, unique/non-empty identifiers, or non-empty crime labels.
- Daily forecasting currently omits days with zero incidents when estimating its trend.
- Model methods do not explicitly guard against unfitted use or malformed targets.
- The README project tree mentions files that do not exist in the current tree.

## Decisions and constraints

- Keep CRAVE as a synthetic-data research/engineering CLI and Python library. Do not introduce person-level scoring, live surveillance, or operational policing features.
- Preserve the existing repository visibility and licence.
- No paid infrastructure or hosted deployment is required for this CLI project; provide a local container execution path instead.
- The GitHub integration offers file/tree/commit operations but no dedicated tag-creation action. The starting commit is preserved on a backup branch; the requested tag remains blocked by tool capability.
- A local `git clone` could not resolve `github.com` in this execution environment. Repository changes and CI verification will use the connected GitHub integration.
- Branch-protection status could not be read because the GitHub integration returned 403 for that endpoint; no rulesets were returned.

## Pending

- [ ] Harden validation, feature engineering, aggregation, forecasts, model lifecycle, and CLI behaviour.
- [ ] Add packaging metadata, broader tests, CI, and Docker support.
- [ ] Update README, changelog, environment example, ignore rules, and architecture/responsible-use documentation.
- [ ] Verify pushes, CI results, and a clean-install path; record any remaining environment blockers.
- [ ] Create a release tag only if completion is demonstrated and tag creation is available.

## Next steps

Implement the runtime and packaging changes, execute the expanded test suite, then commit and push stable units to `main`. Keep this file current after each milestone.
