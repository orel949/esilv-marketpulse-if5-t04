"""Selection of a period in the aligned series."""

Row = dict
Series = dict[str, list[Row]]

# Number of trading days kept for each period, None means the whole series.
PERIODS: dict[str, int | None] = {"1M": 21, "3M": 63, "6M": 126, "1Y": None}


def filter_period(aligned: Series, period: str) -> Series:
    """Keep the last common dates of the aligned series for the given period."""
    if period not in PERIODS:
        raise ValueError(f"Unknown period: {period}. Expected one of: {', '.join(PERIODS)}")

    days = PERIODS[period]
    if days is None:
        return {ticker: list(rows) for ticker, rows in aligned.items()}
    return {ticker: rows[-days:] for ticker, rows in aligned.items()}
