"""Shared fixtures: small fictitious series in the canonical row format."""

import pytest

Row = dict
Series = dict[str, list[Row]]


def make_row(date: str, ticker: str, close: float) -> Row:
    """Build one canonical row around a closing price."""
    return {
        "date": date,
        "ticker": ticker,
        "open": float(close),
        "high": float(close) + 1.0,
        "low": float(close) - 1.0,
        "close": float(close),
        "volume": 1000,
    }


@pytest.fixture
def three_series() -> Series:
    """NVDA and NDX have 4 dates, AMD has no row on 2026-03-04."""
    return {
        "NVDA": [
            make_row("2026-03-02", "NVDA", 80.0),
            make_row("2026-03-03", "NVDA", 100.0),
            make_row("2026-03-04", "NVDA", 95.0),
            make_row("2026-03-05", "NVDA", 88.0),
        ],
        "AMD": [
            make_row("2026-03-02", "AMD", 200.0),
            make_row("2026-03-03", "AMD", 210.0),
            make_row("2026-03-05", "AMD", 190.0),
        ],
        "NDX": [
            make_row("2026-03-02", "NDX", 1000.0),
            make_row("2026-03-03", "NDX", 1010.0),
            make_row("2026-03-04", "NDX", 1015.0),
            make_row("2026-03-05", "NDX", 1020.0),
        ],
    }


@pytest.fixture
def empty_series() -> Series:
    """The three tickers are present but have no rows."""
    return {"NVDA": [], "AMD": [], "NDX": []}


@pytest.fixture
def one_point_series() -> Series:
    """Each ticker has a single row, too short to compute a return."""
    return {
        "NVDA": [make_row("2026-03-02", "NVDA", 80.0)],
        "AMD": [make_row("2026-03-02", "AMD", 200.0)],
        "NDX": [make_row("2026-03-02", "NDX", 1000.0)],
    }


@pytest.fixture
def no_common_dates() -> Series:
    """No date is shared by the three tickers."""
    return {
        "NVDA": [make_row("2026-03-02", "NVDA", 80.0)],
        "AMD": [make_row("2026-03-03", "AMD", 200.0)],
        "NDX": [make_row("2026-03-04", "NDX", 1000.0)],
    }


@pytest.fixture
def known_closes() -> list[Row]:
    """NVDA rows with closes 100, 120, 90 and 150, easy to check by hand."""
    return [
        make_row("2026-03-02", "NVDA", 100.0),
        make_row("2026-03-03", "NVDA", 120.0),
        make_row("2026-03-04", "NVDA", 90.0),
        make_row("2026-03-05", "NVDA", 150.0),
    ]
