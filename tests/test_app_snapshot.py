"""Test the snapshot contract without data downloads."""

from fake_snapshot import FAKE_SNAPSHOT

from app.snapshot import Series, build_snapshot_from_series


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
