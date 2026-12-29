"""Tests for the data source choice and its fallback."""

import pytest

from data import source
from data.errors import DataUnavailableError

FAKE_SERIES = {"NVDA": [{"ticker": "NVDA"}], "AMD": [{"ticker": "AMD"}], "NDX": [{"ticker": "NDX"}]}


def yahoo_fails():
    raise DataUnavailableError("Failed tickers: NVDA")


def test_get_prices_live_saves_the_cache(monkeypatch):
    saved = []
    monkeypatch.setattr(source.yahoo, "fetch_universe", lambda: FAKE_SERIES)
    monkeypatch.setattr(source.cache, "save_cache", lambda series: saved.append(series))

    series, mode, warnings = source.get_prices("yahoo")

    assert (series, mode, warnings) == (FAKE_SERIES, "LIVE", [])
    assert saved == [FAKE_SERIES]


def test_get_prices_falls_back_to_cache(monkeypatch):
    monkeypatch.setattr(source.yahoo, "fetch_universe", yahoo_fails)
    monkeypatch.setattr(source.cache, "load_cache", lambda: FAKE_SERIES)

    series, mode, warnings = source.get_prices("yahoo")

    assert series == FAKE_SERIES
    assert mode == "CACHE"
    assert len(warnings) == 1
    assert "cached data" in warnings[0]


def test_get_prices_falls_back_to_sample(monkeypatch):
    monkeypatch.setattr(source.yahoo, "fetch_universe", yahoo_fails)
    monkeypatch.setattr(source.cache, "load_cache", lambda: None)

    series, mode, warnings = source.get_prices("yahoo")

    assert set(series) == {"NVDA", "AMD", "NDX"}
    assert mode == "SAMPLE"
    assert len(warnings) == 1
    assert "sample data" in warnings[0]


def test_get_prices_sample_source_has_no_warning(monkeypatch):
    def must_not_be_called():
        raise AssertionError("Yahoo Finance must not be called in sample mode")

    monkeypatch.setattr(source.yahoo, "fetch_universe", must_not_be_called)

    series, mode, warnings = source.get_prices("sample")

    assert set(series) == {"NVDA", "AMD", "NDX"}
    assert (mode, warnings) == ("SAMPLE", [])


def test_get_prices_rejects_unknown_source():
    with pytest.raises(ValueError, match="Unknown source"):
        source.get_prices("bloomberg")
