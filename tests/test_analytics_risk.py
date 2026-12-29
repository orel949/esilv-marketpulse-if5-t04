"""Tests for the risk indicators."""

import math

import pytest

from analytics.risk import annualized_volatility, max_drawdown


def test_volatility_of_constant_prices_is_zero(known_closes):
    """A price that never moves has no volatility."""
    for row in known_closes:
        row["close"] = 100.0

    assert annualized_volatility(known_closes) == 0


def test_volatility_known_value(known_closes):
    """Returns of +10 % and -10 % have a standard deviation of sqrt(200)."""
    rows = known_closes[:3]
    rows[1]["close"] = 110.0
    rows[2]["close"] = 99.0

    assert annualized_volatility(rows) == pytest.approx(math.sqrt(200) * math.sqrt(252))


def test_volatility_requires_three_prices(known_closes):
    """Two prices give one return, which is not enough."""
    with pytest.raises(ValueError, match="At least 3 rows"):
        annualized_volatility(known_closes[:2])


def test_max_drawdown_known_value(known_closes):
    """The largest fall is from 120 to 90, which is -25 %."""
    assert max_drawdown(known_closes) == pytest.approx(-25.0)


def test_max_drawdown_is_zero_when_prices_only_rise(known_closes):
    """100 -> 120 never falls, so the drawdown is 0."""
    assert max_drawdown(known_closes[:2]) == 0


def test_max_drawdown_requires_one_row(empty_series):
    """No drawdown can be computed without a price."""
    with pytest.raises(ValueError, match="At least 1 row"):
        max_drawdown(empty_series["NVDA"])
