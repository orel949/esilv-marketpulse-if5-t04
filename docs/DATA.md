# Data pipeline

This document describes where MarketPulse gets its market data, how the data is shaped and checked, and what its limits are. The code lives in `src/data/` (block A).

## 1. Universe

| Role | Name | Internal ticker | Yahoo Finance symbol |
|---|---|---|---|
| Instrument | NVIDIA Corp. | `NVDA` | `NVDA` |
| Instrument | Advanced Micro Devices | `AMD` | `AMD` |
| Benchmark | NASDAQ-100 | `NDX` | `^NDX` |

- The universe is defined once, in `src/data/symbols.py` (`INSTRUMENTS`, `BENCHMARK`, `TICKERS`, `NAMES`, `YAHOO_SYMBOLS`). No other module writes a ticker by hand.
- On Yahoo Finance, index symbols start with `^`. This provider detail stays inside `src/data/`: the rest of the code only knows the internal tickers `NVDA`, `AMD` and `NDX`. Changing provider would only change `YAHOO_SYMBOLS`.

## 2. Source: Yahoo Finance

- Library: [`yfinance`](https://pypi.org/project/yfinance/), a community library that reads Yahoo Finance. It is not an official API and Yahoo can change or limit it at any time.
- Request (`src/data/yahoo.py`, `fetch_yahoo_prices`):

```python
yf.Ticker(YAHOO_SYMBOLS[ticker]).history(period="1y", interval="1d", auto_adjust=True)
```

- **Period:** one rolling year (`"1y"`). **Frequency:** daily (`"1d"`), US trading days only.
- **Adjusted prices** (`auto_adjust=True`): Yahoo Finance close prices are already adjusted for splits; `auto_adjust=True` also adjusts open, high, low and close for dividends, so that returns include them. Over our one-year window the effect is small (no split for NVDA or AMD in the period, small dividends, and NDX is a price index), but the method stays correct for any period or ticker.
- `fetch_universe` downloads the three tickers. If one of them fails, it still tries the others, then raises a single `DataUnavailableError` that names every failed ticker (for example `Failed tickers: AMD, NDX`).

## 3. Canonical row

Every module of the project exchanges prices as lists of dictionaries with exactly these seven keys:

| Key | Type | Rule | Example |
|---|---|---|---|
| `date` | `str` | format `YYYY-MM-DD` | `"2026-03-02"` |
| `ticker` | `str` | internal ticker, never `^NDX` | `"NDX"` |
| `open`, `high`, `low`, `close` | `float` | adjusted, strictly positive | `118.4` |
| `volume` | `int` | 0 allowed (indices often have no volume) | `245000000` |

Each list is sorted by ascending date. A full dataset is a dictionary `{"NVDA": [...], "AMD": [...], "NDX": [...]}`.

**Conversion from Yahoo** (`normalize_history`):

- The Yahoo columns `Open`, `High`, `Low`, `Close`, `Volume` are renamed to the canonical keys; other columns (`Dividends`, `Stock Splits`) are ignored.
- The date comes from the index of the Yahoo DataFrame, formatted as `YYYY-MM-DD`.
- A row with a missing price is **dropped**, never replaced by 0 (a zero price would create a fake -100 % return). A missing volume becomes 0.
- An unknown ticker or a missing Yahoo column raises a `ValueError` with a clear message.

## 4. Data modes and fallback

`get_prices(source)` in `src/data/source.py` returns `(series, mode, warnings)`. The mode is always shown in the dashboard.

| Mode | When | Data | Warning |
|---|---|---|---|
| **LIVE** | Yahoo Finance answered for the three tickers | downloaded at startup; also saved to the cache | none |
| **CACHE** | Yahoo failed, a complete cache exists | last download, read from `data/raw/` | « Yahoo Finance unavailable (…): cached data shown. » |
| **SAMPLE** | Yahoo failed and no cache, or `source="sample"` | fictitious offline dataset | when Yahoo failed: « … sample data shown, not real prices. » |

Fallback order with `source="yahoo"`: **Yahoo Finance → local cache → sample dataset**. The application therefore always opens, and it always says where its numbers come from. Sample data is never presented as real data.

## 5. Local cache

- `save_cache(series)` writes one CSV per ticker: `data/raw/NVDA.csv`, `data/raw/AMD.csv`, `data/raw/NDX.csv`, with the canonical columns.
- `load_cache()` reads them back with the canonical types, or returns `None` if one file is missing (a partial cache is never used).
- `data/raw/` is ignored by Git: downloaded market data is never committed.

## 6. Sample dataset

- File: `data/sample/prices_sample.csv`, loaded by `load_sample_prices()` in `src/data/sample.py`.
- 20 business days from 2026-03-02 for `NVDA`, `AMD` and `NDX`; **fictitious, deterministic values**.
- `AMD` misses one date (2026-03-11) on purpose, to test the alignment on common dates; `NDX` has a volume of 0, like on Yahoo Finance.
- Used by the tests, by the CI (which never calls Yahoo Finance) and for offline demos (`bash scripts/run.sh sample`).

## 7. Quality checks

`validate_rows(rows)` and `validate_series(series)` in `src/data/quality.py` return a **list of messages**, one per problem, instead of stopping at the first one. An empty list means the data is valid.

| Check | Example message |
|---|---|
| all seven keys present | `row 3: missing keys close` |
| known ticker | `row 0: unknown ticker AAPL` |
| date in `YYYY-MM-DD` format | `row 2: malformed date '2026/03/02'` |
| strictly positive prices | `row 5: close must be positive, got -1.0` |
| `high` not lower than `low` | `row 1: high 98.0 is lower than low 99.0` |
| non-negative volume | `row 4: negative volume -5` |
| no duplicate date per ticker | `row 7: duplicate date 2026-03-02 for NVDA` |
| every ticker present and non-empty | `AMD: empty series` |

## 8. Example run

Real download on 2026-12-23 (`get_prices("yahoo")`):

```
Mode: LIVE | Warnings: []
NVDA 251 rows | 2025-12-23 -> 2026-12-23
AMD 251 rows | 2025-12-23 -> 2026-12-23
NDX 251 rows | 2025-12-23 -> 2026-12-23
Quality problems: []
```

To reproduce it from the repository root:

```bash
PYTHONPATH=src python -c "from data.source import get_prices; s, m, w = get_prices('yahoo'); print(m, w, {t: len(r) for t, r in s.items()})"
```

## 9. Limitations

- **Unofficial source:** `yfinance` can break when Yahoo changes its website, and Yahoo can rate-limit repeated requests. The cache and the sample dataset keep the application usable, and the mode tells the user.
- **Adjusted prices are recomputed by Yahoo:** past adjusted values can change slightly after a new dividend or split, so two downloads made on different days may not match exactly.
- **Rolling window:** « 1 year » ends on the day of the download; results change from one day to the next.
- **US trading calendar:** weekends and US public holidays are absent. They are not missing data. Dates missing for only one series are handled by the alignment in `src/analytics/` (block B), which keeps common dates only and counts the dropped ones.
- **No intraday data, no currency conversion:** all three series are daily and quoted in US dollars (index points for `NDX`).

## 10. Files

| File | Role |
|---|---|
| `src/data/symbols.py` | universe and Yahoo symbols |
| `src/data/errors.py` | `DataUnavailableError` |
| `src/data/yahoo.py` | Yahoo download and conversion to canonical rows |
| `src/data/sample.py` | offline sample dataset |
| `src/data/quality.py` | quality checks |
| `src/data/cache.py` | local CSV cache |
| `src/data/source.py` | source choice and fallback (LIVE / CACHE / SAMPLE) |
| `tests/test_data_*.py` | tests of the data layer, without network |
