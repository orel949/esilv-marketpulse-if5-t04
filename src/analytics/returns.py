"""Returns computed from the closing prices of one ticker."""

Row = dict
Point = dict


def period_return(rows: list[Row]) -> float:
    """Return the change between the first and the last close, in percent."""
    if len(rows) < 2:
        raise ValueError("At least 2 rows are needed to compute a return")

    return (rows[-1]["close"] / rows[0]["close"] - 1) * 100


def daily_returns(rows: list[Row]) -> list[Point]:
    """Return the change from one close to the next, in percent.

    Each value is dated on the day of arrival, so there is one point less than rows.
    """
    if len(rows) < 2:
        raise ValueError("At least 2 rows are needed to compute daily returns")

    return [
        {"date": current["date"], "value": (current["close"] / previous["close"] - 1) * 100}
        for previous, current in zip(rows, rows[1:], strict=False)
    ]


def base_100(rows: list[Row]) -> list[Point]:
    """Rescale the closes so that the first one is worth 100."""
    if not rows:
        raise ValueError("At least 1 row is needed to compute the base 100")

    first_close = rows[0]["close"]
    return [{"date": row["date"], "value": row["close"] / first_close * 100} for row in rows]


def cumulative_returns(rows: list[Row]) -> list[Point]:
    """Return the change since the first close at every date, in percent."""
    return [{"date": point["date"], "value": point["value"] - 100} for point in base_100(rows)]
