"""Risk indicators computed from the closing prices."""

import math
import statistics

from analytics.returns import daily_returns

Row = dict

TRADING_DAYS_PER_YEAR = 252


def annualized_volatility(rows: list[Row]) -> float:
    """Return the standard deviation of daily returns over one year, in percent."""
    if len(rows) < 3:
        raise ValueError("At least 3 rows are needed to compute the volatility")

    returns = [point["value"] for point in daily_returns(rows)]
    return statistics.stdev(returns) * math.sqrt(TRADING_DAYS_PER_YEAR)


def max_drawdown(rows: list[Row]) -> float:
    """Return the largest fall from a previous high, in percent (0 or negative)."""
    if not rows:
        raise ValueError("At least 1 row is needed to compute the drawdown")

    highest = rows[0]["close"]
    worst = 0.0
    for row in rows:
        highest = max(highest, row["close"])
        worst = min(worst, (row["close"] / highest - 1) * 100)
    return worst


def correlation(rows_a: list[Row], rows_b: list[Row]) -> float:
    """Return the Pearson correlation of the daily returns, between -1 and 1."""
    if len(rows_a) != len(rows_b):
        raise ValueError("Both series must have the same length")
    if len(rows_a) < 3:
        raise ValueError("At least 3 rows are needed to compute the correlation")

    returns_a = [point["value"] for point in daily_returns(rows_a)]
    returns_b = [point["value"] for point in daily_returns(rows_b)]
    return statistics.correlation(returns_a, returns_b)
