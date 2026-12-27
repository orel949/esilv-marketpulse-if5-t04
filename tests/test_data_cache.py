"""Tests for the local CSV cache."""

from data.cache import load_cache, save_cache
from data.sample import load_sample_prices


def test_cache_round_trip(tmp_path):
    series = load_sample_prices()

    directory = save_cache(series, tmp_path)
    loaded = load_cache(tmp_path)

    assert directory == tmp_path
    assert sorted(path.name for path in tmp_path.iterdir()) == ["AMD.csv", "NDX.csv", "NVDA.csv"]
    assert loaded == series


def test_load_cache_returns_none_when_empty(tmp_path):
    assert load_cache(tmp_path) is None


def test_load_cache_returns_none_when_a_ticker_is_missing(tmp_path):
    series = load_sample_prices()
    save_cache({"NVDA": series["NVDA"], "AMD": series["AMD"]}, tmp_path)

    assert load_cache(tmp_path) is None
