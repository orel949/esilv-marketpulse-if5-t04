"""Tests for the investment universe."""

from data.errors import DataUnavailableError
from data.symbols import BENCHMARK, INSTRUMENTS, NAMES, TICKERS, YAHOO_SYMBOLS


def test_universe_has_two_instruments_and_no_aapl():
    assert INSTRUMENTS == ("NVDA", "AMD")
    assert BENCHMARK == "NDX"
    assert TICKERS == ("NVDA", "AMD", "NDX")
    assert "AAPL" not in TICKERS


def test_every_ticker_has_a_name_and_a_yahoo_symbol():
    for ticker in TICKERS:
        assert NAMES[ticker]
        assert YAHOO_SYMBOLS[ticker]
    assert set(NAMES) == set(TICKERS)
    assert set(YAHOO_SYMBOLS) == set(TICKERS)


def test_ndx_maps_to_caret_symbol():
    assert YAHOO_SYMBOLS["NDX"] == "^NDX"
    assert all(not ticker.startswith("^") for ticker in TICKERS)


def test_data_unavailable_error_is_an_exception():
    assert issubclass(DataUnavailableError, Exception)
