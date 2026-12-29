"""Returns computed from the closing prices of one ticker."""

Row = dict


def period_return(rows: list[Row]) -> float:
    """Return the change between the first and the last close, in percent."""
    if len(rows) < 2:
        raise ValueError("At least 2 rows are needed to compute a return")

    return (rows[-1]["close"] / rows[0]["close"] - 1) * 100
