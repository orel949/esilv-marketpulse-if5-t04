# MarketPulse IF5-T04 · individual evidence

## Student

- Name: Aurélien Pichard
- GitHub: @orel949
- Block: A · Data (`src/data/`, `data/sample/`)
- Also: repository owner (settings, protection of `main`, project board), reviewer of block D (@tom-dehecohen), opener of the Issues of block C (@Anais2801)

## Contribution

| Issue | Title | Branch | Pull Request | My commit | Merge commit |
|---|---|---|---|---|---|
| #8 (A1) | docs: write the project scope | `docs/issue-8-project-scope` | #26 | 42f4e77, 2ac9783 | 4254046 |
| #9 (A2) | feat: define the investment universe | `feature/issue-9-universe` | #53 | 8656ab4 | 5ebe1ae |
| #10 (A3) | feat: normalize Yahoo history into canonical rows | `feature/issue-10-normalize-yahoo` | #59 | 534ea00 | 35bea3b |
| #11 (A4) | feat: fetch one ticker from Yahoo Finance | `feature/issue-11-fetch-yahoo` | #65 | c68fe2a | 719383c |
| #12 (A5) | feat: fetch the full universe | `feature/issue-12-fetch-universe` | #69 | 446841e | 6d8b432 |
| #13 (A6) | feat: add the offline sample dataset | `feature/issue-13-sample-data` | #60 | ff24038 | dafda96 |
| #14 (A7) | feat: validate data quality | `feature/issue-14-data-quality` | #61 | d533170 | 4a61f7b |
| #15 (A8) | feat: cache downloaded prices locally | `feature/issue-15-cache` | #66 | 18379a0 | 61f8031 |
| #16 (A9) | feat: choose the data source with fallback | `feature/issue-16-source-fallback` | #72 | 258e4fa | 1ded228 |
| #17 (A10) | docs: document the data pipeline | `docs/issue-17-data-doc` | #81 | bf305a6 | 91a86b4 |
| #19 (A12) | docs: add individual evidence for A | `docs/issue-19-evidence-A` | #98 | a1f44f9, 828c4a3 | a979d30 |
| #18 (A11) | docs: prepare the final release and evidence index | `docs/issue-18-final-release` | [#102](https://github.com/orel949/esilv-marketpulse-if5-t04/pull/102) | 9ff6b0d | |

### Pull Requests reviewed (block D, @tom-dehecohen)

| PR | Issue | Outcome |
|---|---|---|
| #52 | D1 structure | Request changes (`ruff format --check` failed on 5 files), then approved after the fix |
| #58 | D2 lint job | Approved (checked triggers, action versions, local F401 trial) |
| #62 | D3 test job | Approved |
| #63 | D4 scripts | Approved (ran `check.sh`, executable modes) |
| #64 | D5 templates | Request changes (TD and fork leftovers in the templates), then approved after the fix |
| #67 | D6 contributing guide | Approved |
| #68 | D8 release workflow | Approved (tested `next_version.sh` on 8 cases) |
| #83 | D11 repository settings | Request changes (label list did not match the screenshot), then approved after the fix |
| #89 | D7 README | Request changes (missing links to DATA.md and METHODOLOGY.md), then approved after the fix |
| #94 | D9 reproducibility | Approved (ran `repro_check.sh` on a clean clone) |
| #95 | D10 limitations | Approved, then approved again after the README conflict with #94 was resolved |

### Other contributions

- Issues opened for the team (block C, @Anais2801): #1 to #7 and #20 to #25 (C1 to C13).
- Repository settings: collaborators invited, Issues and Projects enabled, merge commits only, automatic deletion of merged branches, protection of `main` (pull request, 1 approval, required checks `lint` and `test`, no bypass).
- GitHub Project board « MarketPulse IF5-T04 »: created, linked to the repository, auto-add and auto-done workflows, Write access for the team and Read access for the instructor.

## Work done

I built the data layer of MarketPulse. `src/data/` downloads one year of adjusted daily prices for NVDA, AMD and the NASDAQ-100 from Yahoo Finance, converts them into the canonical rows used by the whole team, checks their quality, keeps a local cache and falls back to an offline sample dataset, always reporting the mode (LIVE, CACHE or SAMPLE). The layer is covered by 40 tests that never use the network, and documented in `docs/DATA.md`.

## Main difficulty

Testing the Yahoo download without network. The CI must never call Yahoo Finance, but `fetch_yahoo_prices` still has to be checked. I replaced `yf.Ticker` with a fake object through `monkeypatch`: the tests check the parameters sent to Yahoo (symbol `^NDX`, one year, daily, `auto_adjust=True`) and the error handling, without any network call, and a real download confirmed the result (252 rows per ticker, no quality problem).

A second point came from the review of @clemencemorin: I first wrote that adjusted prices were needed because of NVIDIA's 10-for-1 split, but Yahoo close prices are already split-adjusted and that split (June 2024) is outside our period. `auto_adjust=True` mainly adds the dividend adjustment. I corrected the documentation accordingly.

## Evidence

- 01_final_market_data.png: real download with `get_prices("yahoo")`, mode LIVE, 252 rows per ticker, no quality problem.
- 02_dash_dashboard.png: the final dashboard in LIVE mode, with the period and metric selectors.
- 03_final_pull_request.png: PR #72 (A9), linked to Issue #16, reviewed by @clemencemorin and merged.
- 04_reproducible_run.png: `scripts/repro_check.sh` on a clean clone of `main` (commit 902e534): 103 tests passed, app built.
