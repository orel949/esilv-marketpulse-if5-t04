"""Tests for the returns."""

import pytest

from analytics.returns import period_return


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
