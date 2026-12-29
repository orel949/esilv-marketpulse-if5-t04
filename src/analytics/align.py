"""Alignment of the three series on their common dates."""

Row = dict
Series = dict[str, list[Row]]


def align_series(series: Series) -> Series:
    """Keep only the dates shared by every ticker, sorted by date.

    Raise ValueError if a series is empty or if no date is shared.
    """
    if not series:
        raise ValueError("No series to align")
    for ticker, rows in series.items():
        if not rows:
            raise ValueError(f"Empty series for {ticker}")

    dates_by_ticker = [{row["date"] for row in rows} for rows in series.values()]
    common_dates = set.intersection(*dates_by_ticker)
    if not common_dates:
        raise ValueError("No common date between the series")

    return {
        ticker: sorted(
            (row for row in rows if row["date"] in common_dates),
            key=lambda row: row["date"],
        )
        for ticker, rows in series.items()
    }


def dropped_dates(series: Series, aligned: Series) -> dict[str, int]:
    """Count the rows removed by the alignment, for each ticker."""
    return {ticker: len(rows) - len(aligned[ticker]) for ticker, rows in series.items()}
