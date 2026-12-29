"""Tests for the returns."""

import pytest

from analytics.returns import base_100, cumulative_returns, daily_returns, period_return


def test_period_return_known_value(three_series):
    """80 -> 100 -> 88 gives (88 / 80 - 1) * 100 = 10 %."""
    rows = [row for row in three_series["NVDA"] if row["date"] != "2026-03-04"]

    assert [row["close"] for row in rows] == [80.0, 100.0, 88.0]
    assert period_return(rows) == pytest.approx(10.0)


def test_period_return_can_be_negative(three_series):
    """200 -> 190 gives (190 / 200 - 1) * 100 = -5 %."""
    assert period_return(three_series["AMD"]) == pytest.approx(-5.0)


def test_period_return_requires_two_points(empty_series, one_point_series):
    """No return can be computed with 0 or 1 row."""
    with pytest.raises(ValueError, match="At least 2 rows"):
        period_return(empty_series["NVDA"])
    with pytest.raises(ValueError, match="At least 2 rows"):
        period_return(one_point_series["NVDA"])


def test_daily_returns_length_and_values(known_closes):
    """100 -> 110 -> 99 gives +10 % then -10 %, dated from the second day."""
    rows = known_closes[:3]
    rows[1]["close"] = 110.0
    rows[2]["close"] = 99.0

    points = daily_returns(rows)

    assert len(points) == len(rows) - 1
    assert [point["date"] for point in points] == ["2026-03-03", "2026-03-04"]
    assert [point["value"] for point in points] == pytest.approx([10.0, -10.0])


def test_daily_returns_requires_two_points(empty_series, one_point_series):
    """No daily return can be computed with 0 or 1 row."""
    with pytest.raises(ValueError, match="At least 2 rows"):
        daily_returns(empty_series["NVDA"])
    with pytest.raises(ValueError, match="At least 2 rows"):
        daily_returns(one_point_series["NVDA"])


def test_base_100_starts_at_100(three_series):
    """Every series starts at exactly 100 and keeps all its dates."""
    for rows in three_series.values():
        points = base_100(rows)

        assert points[0]["value"] == 100
        assert [point["date"] for point in points] == [row["date"] for row in rows]


def test_base_100_last_matches_return(three_series):
    """The last value is 100 plus the return over the period."""
    for rows in three_series.values():
        assert base_100(rows)[-1]["value"] == pytest.approx(100 + period_return(rows))


def test_base_100_requires_one_row(empty_series):
    """There is no first price in an empty series."""
    with pytest.raises(ValueError, match="At least 1 row"):
        base_100(empty_series["NVDA"])


def test_cumulative_returns_equals_base_100_minus_100(three_series):
    """At every date, the cumulative return is the base 100 minus 100."""
    for rows in three_series.values():
        points = cumulative_returns(rows)

        assert len(points) == len(rows)
        for point, base in zip(points, base_100(rows), strict=True):
            assert point["date"] == base["date"]
            assert point["value"] == pytest.approx(base["value"] - 100)


def test_cumulative_returns_known_values(known_closes):
    """100, 120, 90 and 150 give 0 %, +20 %, -10 % and +50 %."""
    values = [point["value"] for point in cumulative_returns(known_closes)]

    assert values == pytest.approx([0.0, 20.0, -10.0, 50.0])
