# Sample dataset

`prices_sample.csv` is a **SAMPLE** dataset: fictitious and deterministic values used by the tests and for offline demos.

- 20 business days from 2026-03-02, tickers `NVDA`, `AMD` and `NDX`, canonical columns `date,ticker,open,high,low,close,volume`.
- `AMD` is missing one date on purpose, to exercise the alignment on common dates.
- `NDX` has a volume of 0, as an index often has on Yahoo Finance.

These are **not real market prices** and must never be presented as LIVE data.
