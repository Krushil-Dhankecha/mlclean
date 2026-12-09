# mlclean daily report — 2026-12-09

## Executive summary

- `main` has not moved since `b48eb32` on 2026-11-02 — **37 days**. PyPI still serves 0.2.0, so every one of the 31 open issues is live for anyone who installs today, including five P0s.
- **PR #49, from the repo's only outside contributor, has been waiting 22 days for a workflow approval that only Krushil can give.** Its CI has never run. This is the third report in a row to say so, and it is the one item here with another person's time in it.
- 27 open PRs, 6 of them stacked on another branch rather than on `main`. The stack has not changed since 11-26; neither has the order it has to merge in.
- The 3.9 CI job fails on every PR except #32, which fixes it and is itself unmerged. So the repo's own gate says "red" on work that is green — the merge queue is blocked by the fix for the thing blocking it.
- Nothing is broken that was working: 51 tests pass in 0.75s, `ruff check` clean, coverage 93%, no TODO/FIXME markers, no dependabot alerts.
- All four README code blocks and both CLI invocations were run against the real Telco file and work. No new user-facing breakage found by dogfooding today.
- mlclean is clean on pandas 3.1.0: no `inplace=` anywhere in the package, and the suite passes with `FutureWarning` and `DeprecationWarning` raised as errors. The pandas 3.1 `Pandas4Warning` deprecation does not touch it.
- Competitive: the weekly sweep was overdue by 6 days and is done. One thing that matters — pyjanitor shipped `flag_outliers` on 2026-12-04 with a choice of IQR or Z-score. mlclean's outlier check names its method but hardcodes 3×IQR, which is what open issue #60 is about.
- scikit-learn 1.10.0rc1 landed on 12-01 with nothing in `impute` or `preprocessing`. ydata-profiling, cleanlab, deepchecks and evidently have not released since April, January, December 2024 and September respectively.
- No new issues were filed today. Everything found is already on the board, and filing a 32nd issue against a repo that has merged nothing in 37 days would make the backlog less readable, not more.

## Repository health

- **Tests:** 51 passed in 0.75s on `main` (`.venv/bin/python -m pytest -q`).
- **Lint:** `ruff check .` — all checks passed.
- **Coverage:** 93% (698 statements, 49 missed). `cleaning.py` is still the floor; `transformer.py` 98%.
- **CI:** last `main` runs are the two dependabot bumps of 2026-12-07, both `success`. On PRs, 6 of 7 matrix jobs pass and `test (ubuntu-latest, 3.9)` fails in 5-7 seconds — issue #31, `ubuntu-latest` no longer ships 3.9. PR #32 moves that job to `ubuntu-24.04` and is fully green.
- **PR #49 has no checks at all.** Its only run is `action_required` from 2026-11-17T08:08Z: it is a fork PR from a first-time contributor, so GitHub holds the workflow until the owner approves it. 22 days.
- **Open PRs:** 27. 21 branch off `main`; 6 are stacked and must merge after their base:
  - `#12 fix/clean-converts-numeric-text` → `refactor/package-layout` (#6)
  - `#38 fix/clean-preserves-index` → `fix/clean-converts-numeric-text` (#12) — two deep
  - `#11 fix/report-precision-blank-sentinels` → `refactor/split-type-checks` (#7)
  - `#19 fix/awkward-column-labels` → `refactor/split-type-checks` (#7)
  - `#33 fix/transformer-contracts` → `ci/python39-runner-pin` (#32)
  - `#37 docs/daily-report-2026-11-11` → `ci/python39-runner-pin` (#32)
  - Merge order that unblocks the most with the fewest rebases: **#32 → #7 → #6 → then the leaves**.
- **Open issues:** 31. Five P0 (#21, #31, #34, #40, #47), 20 P1. Nothing stale in the sense of unreproduced — every one carries a reproduction. #47 is the only one with a fix authored by someone else.
- **Dependencies:** `dependabot/alerts` returns 0. The two 12-07 bump PRs merged and are the only commits on `main` since 11-02 other than nothing — they touched workflow pins and dev extras, not the package.
- **Published version vs main:** PyPI 0.2.0 = `main` = `b48eb32`. 37 days. Every fix on the 27 branches is invisible to users.

## New issues found

No new bug found today that is not already filed.

Two things worth recording rather than filing:

- **Stale package directories in the working tree.** `mlclean/cleaning/` and `mlclean/report/` exist locally as leftovers from checking out `refactor/package-layout`, holding only `__pycache__`. They are untracked and have no `__init__.py`, so imports still resolve to `cleaning.py` and `report.py` — verified by printing `__file__`. Harmless today, but a verification hazard: a future run measuring against the wrong module is exactly the `python -I`/`PYTHONPATH` mistake from the contribution half. Not a repo issue; a note for whoever next measures locally.
- **The Telco audit still contradicts itself**, and it is already filed as #11: finding 2 says `'TotalCharges' is text but 100% of values parse as numbers` and recommends `pd.to_numeric`, while finding 4 reports 11 values with surrounding whitespace. Those 11 are blank strings, so the recommended call raises and the "100%" is a rounded 99.84%. Fix is on `fix/report-precision-blank-sentinels` (PR #11), unmerged, so it is still what a user sees.

## User-value opportunities

Ranked by what it changes for a user divided by effort. The top two are not code.

1. **Approve #49's workflow run, review it, merge it.** Effort S — a click and a read. Who it helps: the one person outside this project who has spent their own time on it, plus every user hitting #47 (a nullable boolean column with nulls makes `clean()` raise). Nothing else on this list buys as much for as little.
2. **Merge #32, then the stack in order.** Effort S for #32, M for walking the stack. Who it helps: everyone on 0.2.0, and every future PR, because CI stops lying. This is the single change that converts 37 days of work into something installable.
3. **Cut 0.3.0 once the stack is in.** Effort S after 2. 31 issues' worth of fixes reaching users is the whole point of the branches existing.
4. **Give the outlier check a `k` and a method.** Effort S for `k`, M for adding a Z-score option. Who it helps: anyone with a concentrated numeric column, which is #60 — a quarter of a column flagged as outliers. pyjanitor shipped a method choice on 12-04, so "which rule did you use and can I change it" is now table stakes rather than a nicety. mlclean already names `3×IQR` in the message, which is more than pyjanitor's docs promise; the gap is only that the number cannot be changed.
5. **Test the declared pandas floor.** Effort M, filed as #17. `pandas>=1.5` is asserted and never exercised, and it gets harder to honour as pandas 3.1 pulls the numpy floor to 2.0.2. Tie-break against 4: 4 has a user complaining, 5 does not.

## Competitive insights

Weekly sweep, 6 days overdue, done today. Releases since the 11-26 sweep, read off PyPI upload dates rather than changelogs:

| tool | latest | moved since 11-26? |
|---|---|---|
| pyjanitor | 0.32.86 (12-05) | **yes — 5 releases** |
| soda-core | 4.34.0 (12-08) | yes — 4.33, 4.34 |
| scikit-learn | 1.10.0rc1 (12-01) | yes — rc only |
| pandas | 3.1.2 (11-30) | yes — patch |
| polars | 2.2.0 (11-24) | no |
| great-expectations | 1.25.0 (11-12) | no |
| pandera | 0.36.0 (11-10) | no |
| ydata-profiling | 4.18.4 (2026-04-22) | no |
| cleanlab | 2.9.0 (2026-01-13) | no |
| deepchecks | 0.19.1 (2024-12-15) | no |
| evidently | 0.7.23 (2026-09-11) | no |
| openclean-core | 0.4.1 (2021-06-16) | no |

Three implications, and only three:

- **pyjanitor 0.32.85 added `flag_outliers`** — one numeric column, IQR or Z-score, "sensible defaults". That is the first time a comparable has shipped a user-choosable outlier rule. It does not threaten mlclean's position (pyjanitor is a verb library, not an auditor, and it flags rather than explains), but it does raise the bar on #60. Fits scope. Value medium, effort S for `k`.
- **pandas 3.1's `inplace=True` deprecation is a non-event here, measured rather than assumed.** No `inplace` occurrence anywhere in `mlclean/` or `tests/`, and the suite passes with `FutureWarning` and `DeprecationWarning` as errors on pandas 3.1.0 / numpy 2.5.4. Worth having checked, because the same deprecation is what will break the libraries that still pass `inplace=True`.
- **scikit-learn 1.10's dev changelog has nothing in `impute` or `preprocessing`** — the visible entries are tree internals and metadata routing for the HistGradientBoosting estimators. The "any mlclean API harder than the sklearn equivalent loses" risk did not move.

Negative result worth keeping: deepchecks has not released in just under two years. The 11-02 conclusion that its tabular users are homeless and are `compare_train_test`'s audience still holds, and nothing has appeared to serve them.

## Recommended work for today

1. **Approve the workflow run on #49** (Actions → the `action_required` run of 2026-11-17 → "Approve and run"), then read the diff. First step: open https://github.com/Krushil-Dhankecha/mlclean/pull/49 and click Approve.
2. **Merge #32.** It is green on all 7 jobs, it is the only PR that is, and it is what makes every other PR's CI readable. First step: `gh pr view 32 --json statusCheckRollup` to confirm, then merge.
3. **Rebase #33 and #37 onto `main`** once #32 lands, so the two branches stacked on it stop being stacked. First step: `git rebase --onto main ci/python39-runner-pin fix/transformer-contracts`.

## Recommended work for this week

1. #49 approved, reviewed, merged — unblocks the outside contributor and closes P0 #47.
2. #32 merged — unblocks CI as a signal for all 26 other PRs.
3. #7 (`refactor/split-type-checks`) then #6 (`refactor/package-layout`) — unblocks #11, #19, #12 and, behind #12, #38. Four fixes for two merges.
4. Release 0.3.0 — unblocks everything above actually reaching a user; 37 days of invisible work ends here.
5. #60's `k` parameter on the outlier check — unblocks nothing, but it is the one item with a competitor moving on it and it is an afternoon.

## Risks

- **Adoption, and it is the live one: the outside contributor has had no response for 22 days.** A first contribution that sits unapproved is how a repo stops getting them. There is one fork of this repo and it is theirs.
- **Inaction on the stack is a user-facing risk, not housekeeping.** Five P0s are in 0.2.0 right now: `MLCleaner.transform` has no column contract (#21), `clean()` renumbers the index so cleaned rows cannot be matched back (#34), the detected id column is hidden from the duplicate check (#40), and a nullable boolean column with nulls makes `clean()` raise (#47). Each has a fix. None is installable.
- **CI credibility.** A gate that is red on correct work trains everyone to ignore it, and the longer #32 waits the more that habit sets.
- **Technical: the stack ages.** Six PRs are based on other branches. Every day `main` could have moved but did not is a day the rebase stays cheap — this is the one risk that inaction currently reduces, and it will reverse the moment the first merge lands.
- **Product: no new user signal.** 12 downloads a week, 0 stars, 1 fork. Nothing in the backlog came from a user report; all 31 issues are self-found. That is fine at this stage but it means priority is being set by inspection, not demand.
- **Privacy/security: nothing found.** No alerts, no secret in the tree, reports embed no data samples by default.

## Metrics to watch

| Metric | Today | Previous | Note |
|---|---|---|---|
| Stars | 0 | 0 | unchanged since the first run |
| Forks | 1 | 1 | the fork that sent #49 |
| Outside contributors | 1 | 1 | `Theankitmishra`, #49, CI unapproved — **22 days** |
| Open issues | 31 | 31 | none filed, none closed since 11-26 |
| Open PRs | 27 | 27 | this report makes 28 |
| Tests | 51 (`main`) | 51 | 0.75s |
| Coverage | 93% | 93% | `cleaning.py` still the floor |
| CI jobs green | 6 of 7 | 6 of 7 | only `ubuntu-latest, 3.9` fails (#31, fix in #32) |
| PyPI version | 0.2.0 | 0.2.0 | `main` at `b48eb32` for **37 days** |
| PyPI downloads | 12 week / 40 month | 7 week / 129 month | the month figure fell as the early spike aged out |
| Install from clean venv | yes | yes | 0.2.0 imports and audits on pandas 3.1.0 / numpy 2.5.4 |
| README examples run | yes, all 4 blocks | yes, all 4 | on real Telco, 7,043 × 21 |
| CLI invocations run | yes | yes | exit 0 on Telco with no `--fail-on` |
| pandas 3.1 deprecations | 0 | not measured | no `inplace=`; suite clean with warnings as errors |
| Datasets dogfooded | 1 (Telco) | 2 | Criteo not re-run; no new scale question today |
| Competitor sweep | full, 4 of 12 moved | full, 4 of 16 moved | next due 2026-12-16 |

## Decision needed from owner

1. **Approve the held workflow run on PR #49, from `Theankitmishra`?** Only you can; GitHub holds first-time contributors' workflows for the repo owner. Options: approve and review (recommended), or close it with a reason. 22 days of silence is the worst of the three. **Recommended: approve, today.**
2. **Merge #32 (`ci/python39-runner-pin`)?** It is the only green PR and the reason the other 26 look red. Options: merge as is (recommended), or drop 3.9 from the matrix instead and update the `pandas>=1.5`/`python>=3.9` claim in `pyproject.toml`. **Recommended: merge as is** — it keeps the declared floor honest.
3. **Merge the refactor pair #7 and #6 next, in that order?** They are the bases four other PRs stand on. Options: merge both and let the four rebase cleanly (recommended), or rebase the four onto `main` and close the refactors, which loses the module split. **Recommended: merge both.**
4. **Cut 0.3.0 once 2 and 3 are in?** The version bump belongs in its own PR; nothing in the stack bumps it. Options: release at the end of this week (recommended), or wait for the whole 31-issue backlog, which on current pace means never. **Recommended: release this week with whatever has landed.**
