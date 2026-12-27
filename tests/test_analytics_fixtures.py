"""Tests for the shared fixtures."""

ROW_TYPES = {
    "date": str,
    "ticker": str,
    "open": float,
    "high": float,
    "low": float,
    "close": float,
    "volume": int,
}


def test_fixtures_are_canonical(
    three_series, empty_series, one_point_series, no_common_dates, known_closes
):
    """Every row has the 7 keys with the right types, and dates are sorted."""
    all_series = [three_series, empty_series, one_point_series, no_common_dates]
    all_series.append({"NVDA": known_closes})

    for series in all_series:
        for ticker, rows in series.items():
            dates = [row["date"] for row in rows]
            assert dates == sorted(dates)
            for row in rows:
                assert {key: type(value) for key, value in row.items()} == ROW_TYPES
                assert row["ticker"] == ticker


def test_three_series_has_one_missing_amd_date(three_series):
    """AMD misses 2026-03-04, so the three tickers share 3 dates."""
    lengths = {ticker: len(rows) for ticker, rows in three_series.items()}

    assert lengths == {"NVDA": 4, "AMD": 3, "NDX": 4}
    assert "2026-03-04" not in [row["date"] for row in three_series["AMD"]]


def test_known_closes_values(known_closes):
    """The closes are the ones announced in the spec."""
    assert [row["close"] for row in known_closes] == [100.0, 120.0, 90.0, 150.0]
