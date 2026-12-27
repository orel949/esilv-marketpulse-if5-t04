"""Tests for the Yahoo Finance conversion layer."""

import pandas as pd
import pytest

from data.yahoo import normalize_history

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
