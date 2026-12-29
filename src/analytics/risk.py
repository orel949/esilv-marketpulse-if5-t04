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
