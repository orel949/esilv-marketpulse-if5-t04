"""Test the snapshot contract without data downloads."""

import pytest
from fake_snapshot import FAKE_SNAPSHOT

from analytics.align import align_series
from analytics.period import PERIODS, filter_period
from analytics.returns import period_return
from analytics.risk import annualized_volatility, correlation, max_drawdown
from app.snapshot import Series, build_snapshot, build_snapshot_from_series


def _sample_series() -> Series:
    return {
        ticker: [
            {
                "date": date,
                "ticker": ticker,
                "open": close,
                "high": close,
                "low": close,
                "close": close,
                "volume": 0 if ticker == "NDX" else 10,
            }
            for date, close in zip(("2026-03-02", "2026-03-03"), closes, strict=True)
        ]
        for ticker, closes in {
            "NVDA": (100.0, 110.0),
            "AMD": (100.0, 98.0),
            "NDX": (100.0, 103.0),
        }.items()
    }


def test_snapshot_has_all_views_and_keys() -> None:
    snapshot = build_snapshot_from_series(_sample_series(), "SAMPLE", "Sample data", [])

    assert snapshot.keys() == FAKE_SNAPSHOT.keys()
    assert snapshot["source"] == "Sample data"
    assert snapshot["mode"] == "SAMPLE"
    assert snapshot["instruments"] == ["NVDA", "AMD"]
    assert snapshot["benchmark"] == "NDX"
    assert snapshot["views"].keys() == {"1M", "3M", "6M", "1Y"}
    for view in snapshot["views"].values():
        assert view.keys() == FAKE_SNAPSHOT["views"]["1Y"].keys()
        assert view["common_dates"] == 2


def test_snapshot_base_100_starts_at_100() -> None:
    snapshot = build_snapshot_from_series(_sample_series(), "SAMPLE", "Sample data", [])

    for view in snapshot["views"].values():
        assert view["base_100"].keys() == {"NVDA", "AMD", "NDX"}
        assert all(points[0]["value"] == 100.0 for points in view["base_100"].values())


def test_snapshot_warns_when_many_dates_dropped() -> None:
    series = _sample_series()
    first_row = series["AMD"][0]
    series["AMD"] = [{**first_row, "date": f"2026-02-{day:02d}"} for day in range(1, 7)] + series[
        "AMD"
    ]
    warnings = ["Offline sample"]

    snapshot = build_snapshot_from_series(series, "SAMPLE", "Sample data", warnings)

    assert snapshot["dropped_dates"] == {"NVDA": 0, "AMD": 6, "NDX": 0}
    assert snapshot["warnings"] == ["Offline sample", "AMD: 6 dates dropped during alignment."]
    assert warnings == ["Offline sample"]


def test_snapshot_matches_shared_period_returns(three_series: Series) -> None:
    """The snapshot uses the same aligned, filtered prices as analytics."""
    snapshot = build_snapshot_from_series(three_series, "SAMPLE", "Sample data", [])
    aligned = align_series(three_series)

    for period in PERIODS:
        filtered = filter_period(aligned, period)
        expected = {ticker: period_return(rows) for ticker, rows in filtered.items()}
        assert snapshot["views"][period]["returns"] == pytest.approx(expected)


@pytest.mark.parametrize(
    ("mode", "label"),
    [("LIVE", "Yahoo Finance"), ("CACHE", "Yahoo Finance"), ("SAMPLE", "Sample data")],
)
def test_build_snapshot_uses_the_selected_source(monkeypatch, mode: str, label: str) -> None:
    """Source selection determines both the mode and label, without network access."""
    called = []

    def fake_get_prices(source: str) -> tuple:
        called.append(source)
        return _sample_series(), mode, ["Test warning"]

    monkeypatch.setattr("app.snapshot.get_prices", fake_get_prices)
    snapshot = build_snapshot("yahoo")

    assert called == ["yahoo"]
    assert snapshot["mode"] == mode
    assert snapshot["source"] == label
    assert snapshot["warnings"] == ["Test warning"]


def test_snapshot_keeps_metadata_for_a_short_period() -> None:
    """A one-date view remains displayable and contains no return values."""
    series = {ticker: rows[:1] for ticker, rows in _sample_series().items()}
    snapshot = build_snapshot_from_series(series, "SAMPLE", "Sample data", [])
    view = snapshot["views"]["1Y"]

    assert view["common_dates"] == 1
    assert view["start"] == view["end"]
    assert view["returns"] == {}


def test_snapshot_matches_shared_risk_indicators(three_series: Series) -> None:
    """The snapshot reuses the shared risk and correlation functions."""
    snapshot = build_snapshot_from_series(three_series, "SAMPLE", "Sample data", [])
    aligned = align_series(three_series)
    view = snapshot["views"]["1Y"]

    for ticker, rows in aligned.items():
        assert view["risk"][ticker] == pytest.approx(
            {"volatility": annualized_volatility(rows), "max_drawdown": max_drawdown(rows)}
        )
    for ticker in snapshot["instruments"]:
        assert view["correlation"][ticker] == pytest.approx(
            correlation(aligned[ticker], aligned[snapshot["benchmark"]])
        )


def test_snapshot_keeps_other_indicators_when_correlation_is_undefined(
    three_series: Series,
) -> None:
    """Constant returns make correlation unavailable without blocking the dashboard."""
    for row in three_series["AMD"]:
        row["close"] = 100.0

    snapshot = build_snapshot_from_series(three_series, "SAMPLE", "Sample data", [])
    view = snapshot["views"]["1Y"]

    assert view["correlation"]["AMD"] is None
    assert view["returns"]["AMD"] == 0.0
