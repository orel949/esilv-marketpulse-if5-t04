# MarketPulse IF5-T04: project scope

> Status: **validated** (milestone M0).
> Written on: 2026-12-23. Universe and question validated orally by the instructor.
> (universe spreadsheet presented in class); document approved by the whole team in PR #26.

## 1. Team and repository

| Block | Member | GitHub | Owned folders | Opens the Issues of | Reviews the PRs of |
|---|---|---|---|---|---|
| A · Data | Aurélien Pichard | @orel949 | `src/data/`, `data/sample/` | C | D |
| B · Analytics | Clémence Morin | @clemencemorin | `src/analytics/`, `tests/conftest.py` | D | A |
| C · Dashboard | Anaïs Berkowicz | @Anais2801 | `src/app/` | A | B |
| D · Integration | Tom Dehe-Cohen | @tom-dehecohen | root files, `.github/`, `scripts/`, `docs/` | B | C |

- Repository: https://github.com/orel949/esilv-marketpulse-if5-t04, a **new repository created from scratch, not a fork of the Starter**. Owner: @orel949.
- Instructor invited as a collaborator: to be completed.
- For every Issue, three different people open it, code it (Assignee) and review it (Reviewer). Every member codes, opens Issues for someone else and reviews the PRs of a third member.

## 2. Financial question and audience

**Question:** over the last 12 months, did the leader in AI chips (NVIDIA) outperform the NASDAQ-100 more than its direct competitor (AMD), and with what level of risk?

**Audience:** a student or junior analyst who wants to compare, at a glance, two stocks of the same sector with their benchmark index.

## 3. Universe

| Role | Name | Internal ticker | Yahoo symbol | Listing | Link with the index |
|---|---|---|---|---|---|
| Benchmark | NASDAQ-100 | `NDX` | `^NDX` | NASDAQ (index) | Benchmark |
| Instrument 1 | NVIDIA Corp. | `NVDA` | `NVDA` | NASDAQ Global Select | Component of the NASDAQ-100 |
| Instrument 2 | Advanced Micro Devices | `AMD` | `AMD` | NASDAQ Global Select | Component of the NASDAQ-100 |

- Rationale: two direct competitors in the same sector (semiconductors, GPUs), both in the index, with different trajectories. AAPL is excluded, as required by the project brief.
- Source: Yahoo Finance through the community library `yfinance` (not an official API). Bloomberg is not used.
- The provider symbol `^NDX` only appears in `src/data/`. The rest of the code only uses the internal tickers `NVDA`, `AMD`, `NDX`.

## 4. Period, frequency and data

- Period: **1 year** rolling (`period="1y"`), the same for the three series.
- Frequency: **daily** (`interval="1d"`), US trading days.
- Price used: prices **adjusted** for splits and dividends (`auto_adjust=True`). Yahoo close prices are already split-adjusted; the option also includes dividends in the returns. The NVIDIA 10-for-1 split (June 2024) is outside our period.
- Canonical row, the contract shared by all the code:

| Field | Type | Example |
|---|---|---|
| `date` | `str`, format YYYY-MM-DD | `"2026-03-02"` |
| `ticker` | `str`, internal ticker | `"NVDA"` |
| `open`, `high`, `low`, `close` | `float`, strictly positive | `118.4` |
| `volume` | `int` (0 allowed for the index) | `245000000` |

- Weekends and public holidays do not exist in the series: they are not missing data.
- The three series are aligned on the **intersection** of their dates. No value is invented or replaced by 0. The number of dropped dates per series is displayed.
- Quality: every series is checked (missing fields, zero or negative prices, `high < low`, malformed or duplicate dates).
- Three data modes, always displayed:
  - **LIVE**: data downloaded from Yahoo Finance at startup;
  - **CACHE**: last downloaded data, read back from `data/raw/` when Yahoo does not answer;
  - **SAMPLE**: small fictitious dataset (`data/sample/prices_sample.csv`) for tests and offline demos. It is never presented as real data.

## 5. Indicators

Required:

- return over the period for each series: `(last / first - 1) × 100`;
- daily returns;
- base-100 and cumulative return series for the three series (first common date = 100);
- relative performance of NVDA and AMD against the NDX, in percentage points;
- computed over four periods: 1 month, 3 months, 6 months, 1 year (21, 63, 126 trading days, then the whole series).

Additional, once the core is finished and tested (to answer « with what level of risk »):

- annualized volatility (standard deviation of daily returns × √252);
- maximum drawdown;
- correlation of daily returns with the index.

## 6. Dash dashboard

- Header: instruments and benchmark, source, mode (LIVE, CACHE or SAMPLE), displayed period, frequency, number of common dates.
- Five cards: return of NVDA, AMD and NDX; relative performance NVDA vs NDX and AMD vs NDX (green if positive, red if negative).
- Main chart: three curves (base 100 or cumulative return).
- Secondary chart: relative performance bars.
- **Two interactive controls**: period (1M, 3M, 6M, 1Y) and metric (base 100 or cumulative return).
- Warning banner when the data is not LIVE, when dates were dropped or when a period does not have enough data.
- The dashboard computes nothing: it reads a precomputed « snapshot ».

```
+---------------------------------------------------------------------+
| MarketPulse · NVDA & AMD vs NASDAQ-100                              |
| Source: Yahoo Finance · Mode: LIVE · 1d · 2025-12-23 -> 2026-12-22  |
+---------------------------------------------------------------------+
| Period: [1M] [3M] [6M] (1Y)      Metric: (o) Base 100 ( ) Cumulative |
+-----------+-----------+-----------+----------------+----------------+
| NVDA      | AMD       | NDX       | NVDA vs NDX    | AMD vs NDX     |
| +xx.xx %  | +xx.xx %  | +xx.xx %  | +xx.xx pts     | -x.xx pts      |
+-----------+-----------+-----------+----------------+----------------+
|  Chart: 3 base-100 curves                                           |
+---------------------------------------------------------------------+
|  Chart: relative performance (bars)                                 |
+---------------------------------------------------------------------+
```

## 7. Architecture

```
src/data/        universe, Yahoo download, sample dataset, quality, cache, source choice
src/analytics/   alignment, returns, base 100, relative performance, periods, risk
src/app/         snapshot (combines data + analytics) and Dash dashboard (no calculation)
tests/           deterministic pytest tests, no network
scripts/         setup, check, run, reproducibility, versioning
.github/         CI (lint then tests), release, Issue and PR templates
docs/            scope, data, methodology, contributing, reproducibility, limitations, evidence
evidence/        individual evidence of each member
```

Flow: `src/data` produces canonical rows → `src/analytics` computes → `src/app/snapshot.py` builds a dictionary → `src/app/dashboard.py` displays it.

## 8. Way of working

- Course workflow for every feature: **Issue → Developer + Reviewer → branch → code + validation → Pull Request to `main` → Code Review → merge + sync**.
- No branch without a defined Issue and assigned roles; no direct change to `main`; no merge without a real review; no artificial PR or commit.
- 50 Issues split into milestones: M0 Scope, M1 Foundations, M2 Core, M3 Application, M4 Finishing, M5 Defense. List: *Issues* tab of the repository and *Projects* board « MarketPulse IF5-T04 ».
- Branches `feature/issue-<n>-...`, `fix/issue-<n>-...`, `docs/issue-<n>-...`; commits `feat:`, `fix:`, `docs:`, `test:`, `ci:`, `chore:`.
- Merge with a *merge commit*, so that every member's commits stay visible in the history of `main`.
- Everything in the repository is written in English.

## 9. Running and testing

```bash
bash scripts/setup.sh            # creates .venv and installs the dependencies
bash scripts/check.sh            # ruff check, ruff format --check, pytest -q
bash scripts/run.sh sample       # dashboard on the sample dataset (offline)
bash scripts/run.sh yahoo        # dashboard on Yahoo Finance data
```

The dashboard opens on http://127.0.0.1:8050.

## 10. Quality, CI and versions

- GitHub Actions CI on every PR: job `lint` (`ruff check`, `ruff format --check`), then job `test` (`pytest -q`). No call to Yahoo Finance in the tests or the CI.
- Protected `main`: PR required, one approval, green CI, no direct push.
- SemVer versions: after each merge to `main`, a workflow computes the next version from the commit messages (`fix` → PATCH, `feat` → MINOR, `feat!` → MAJOR) and creates an annotated tag. Final version: `v1.0.0` with a GitHub Release.
- Reproducibility: checked on a clean clone (fresh venv, installation, tests, run) before the final version.

## 11. Risks and exclusions

| Risk | Mitigation |
|---|---|
| Yahoo Finance unavailable or changed | Local cache then sample dataset, mode displayed; tests without network |
| Splits and dividends | Adjusted prices (`auto_adjust=True`) |
| Different dates across series | Intersection of dates, dropped-date counter |
| Inconsistent data | Quality checks before the calculations |
| Forgotten dependency | Check on a clean clone |
| Git conflicts | One folder per member, `main` synced after every merge |

Exclusions: no Bloomberg, no online deployment, no Docker, no database, no investment advice.
