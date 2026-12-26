"""Tests for the Yahoo Finance conversion layer."""

import pandas as pd
import pytest

from data import yahoo
from data.errors import DataUnavailableError
from data.yahoo import fetch_universe, fetch_yahoo_prices, normalize_history

CANONICAL_KEYS = {"date", "ticker", "open", "high", "low", "close", "volume"}


def make_history(dates, closes, volumes=None):
    """Build a small DataFrame shaped like a Yahoo Finance history."""
    volumes = volumes if volumes is not None else [1000] * len(dates)
    return pd.DataFrame(
        {
            "Open": closes,
            "High": [close + 1 for close in closes],
            "Low": [close - 1 for close in closes],
            "Close": closes,
            "Volume": volumes,
            "Dividends": [0.0] * len(dates),
        },
        index=pd.DatetimeIndex(pd.to_datetime(dates), name="Date"),
    )


def test_normalize_history_builds_canonical_rows():
    history = make_history(["2026-03-02", "2026-03-03", "2026-03-04"], [100.0, 101.5, 99.0])

    rows = normalize_history(history, "NVDA")

    assert len(rows) == 3
    assert rows[0] == {
        "date": "2026-03-02",
        "ticker": "NVDA",
        "open": 100.0,
        "high": 101.0,
        "low": 99.0,
        "close": 100.0,
        "volume": 1000,
    }
    for row in rows:
        assert set(row) == CANONICAL_KEYS
        assert isinstance(row["date"], str)
        assert isinstance(row["close"], float)
        assert isinstance(row["volume"], int)


def test_normalize_history_keeps_internal_ticker():
    rows = normalize_history(make_history(["2026-03-02"], [20000.0]), "NDX")

    assert rows[0]["ticker"] == "NDX"


def test_normalize_history_sorts_by_date():
    history = make_history(["2026-03-04", "2026-03-02", "2026-03-03"], [3.0, 1.0, 2.0])

    rows = normalize_history(history, "AMD")

    assert [row["date"] for row in rows] == ["2026-03-02", "2026-03-03", "2026-03-04"]


def test_normalize_history_drops_missing_prices_and_fills_missing_volume():
    history = make_history(
        ["2026-03-02", "2026-03-03", "2026-03-04"],
        [100.0, float("nan"), 102.0],
        volumes=[500, 600, float("nan")],
    )

    rows = normalize_history(history, "AMD")

    assert [row["date"] for row in rows] == ["2026-03-02", "2026-03-04"]
    assert rows[1]["volume"] == 0


def test_normalize_history_rejects_unknown_ticker():
    with pytest.raises(ValueError, match="Unknown ticker"):
        normalize_history(make_history(["2026-03-02"], [1.0]), "AAPL")


def test_normalize_history_rejects_missing_columns():
    history = make_history(["2026-03-02"], [1.0]).drop(columns=["Volume"])

    with pytest.raises(ValueError, match="Volume"):
        normalize_history(history, "NVDA")


class FakeTicker:
    """Stand-in for yfinance.Ticker that records the call and returns a prepared history."""

    calls: list[dict] = []

    def __init__(self, symbol, history=None, error=None):
        self.symbol = symbol
        self._history = history
        self._error = error

    def history(self, **kwargs):
        FakeTicker.calls.append({"symbol": self.symbol, **kwargs})
        if self._error is not None:
            raise self._error
        return self._history


def use_fake_ticker(monkeypatch, history=None, error=None):
    """Replace yfinance.Ticker in data.yahoo so that no network call is made."""
    FakeTicker.calls = []
    monkeypatch.setattr(
        yahoo.yf, "Ticker", lambda symbol: FakeTicker(symbol, history=history, error=error)
    )


def test_fetch_yahoo_prices_uses_adjusted_prices_and_yahoo_symbol(monkeypatch):
    use_fake_ticker(monkeypatch, history=make_history(["2026-03-02", "2026-03-03"], [1.0, 2.0]))

    rows = fetch_yahoo_prices("NDX")

    assert [row["ticker"] for row in rows] == ["NDX", "NDX"]
    assert FakeTicker.calls == [
        {"symbol": "^NDX", "period": "1y", "interval": "1d", "auto_adjust": True}
    ]


def test_fetch_yahoo_prices_raises_on_empty(monkeypatch):
    use_fake_ticker(monkeypatch, history=pd.DataFrame())

    with pytest.raises(DataUnavailableError, match="No Yahoo Finance data for AMD"):
        fetch_yahoo_prices("AMD")


def test_fetch_yahoo_prices_wraps_request_errors(monkeypatch):
    use_fake_ticker(monkeypatch, error=ConnectionError("network down"))

    with pytest.raises(DataUnavailableError, match="network down"):
        fetch_yahoo_prices("NVDA")


def test_fetch_yahoo_prices_rejects_unknown_ticker():
    with pytest.raises(ValueError, match="Unknown ticker"):
        fetch_yahoo_prices("AAPL")


def test_fetch_universe_returns_three_tickers(monkeypatch):
    def fake_fetch(ticker, period="1y", interval="1d"):
        return [{"date": "2026-03-02", "ticker": ticker}]

    monkeypatch.setattr(yahoo, "fetch_yahoo_prices", fake_fetch)

    series = fetch_universe()

    assert list(series) == ["NVDA", "AMD", "NDX"]
    assert series["NDX"][0]["ticker"] == "NDX"


def test_fetch_universe_names_failed_tickers(monkeypatch):
    calls = []

    def fake_fetch(ticker, period="1y", interval="1d"):
        calls.append(ticker)
        if ticker in ("AMD", "NDX"):
            raise DataUnavailableError(f"No Yahoo Finance data for {ticker}")
        return [{"date": "2026-03-02", "ticker": ticker}]

    monkeypatch.setattr(yahoo, "fetch_yahoo_prices", fake_fetch)

    with pytest.raises(DataUnavailableError, match="Failed tickers: AMD, NDX"):
        fetch_universe()
    assert calls == ["NVDA", "AMD", "NDX"]
