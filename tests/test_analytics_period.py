"""Tests for the period filter."""

from datetime import date, timedelta

import pytest

from analytics.period import PERIODS, filter_period


@pytest.fixture
def thirty_days():
    """Three aligned series with 30 generated dates."""
    dates = [(date(2026, 1, 1) + timedelta(days=i)).isoformat() for i in range(30)]
    return {
        ticker: [{"date": day, "ticker": ticker, "close": 100.0} for day in dates]
        for ticker in ("NVDA", "AMD", "NDX")
    }


def test_periods_match_the_spec():
    """The number of trading days is the one written in the spec."""
    assert PERIODS == {"1M": 21, "3M": 63, "6M": 126, "1Y": None}


def test_filter_period_keeps_last_dates(thirty_days):
    """1M keeps the last 21 dates and 1Y keeps everything."""
    one_month = filter_period(thirty_days, "1M")

    assert one_month["NVDA"] == thirty_days["NVDA"][-21:]
    assert filter_period(thirty_days, "1Y") == thirty_days


def test_filter_period_keeps_everything_when_too_short(thirty_days):
    """With only 30 dates, 3M cannot remove anything."""
    assert filter_period(thirty_days, "3M") == thirty_days


def test_filter_period_stays_aligned(thirty_days):
    """The three filtered series have the same dates."""
    filtered = filter_period(thirty_days, "1M")
    dates = {ticker: [row["date"] for row in rows] for ticker, rows in filtered.items()}

    assert dates["NVDA"] == dates["AMD"] == dates["NDX"]


def test_filter_period_rejects_unknown(thirty_days):
    """A period that is not in PERIODS raises an error."""
    with pytest.raises(ValueError, match="Unknown period"):
        filter_period(thirty_days, "2Y")
