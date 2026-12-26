"""Build the data contract consumed by the dashboard."""

Row = dict
Series = dict[str, list[Row]]

NAMES = {
    "NVDA": "NVIDIA Corp.",
    "AMD": "Advanced Micro Devices",
    "NDX": "NASDAQ-100",
}
_PERIOD_LENGTHS = {"1M": 21, "3M": 63, "6M": 126, "1Y": None}


def build_snapshot_from_series(
    series: Series, mode: str, source_label: str, warnings: list[str]
) -> dict:
    """Build the four dashboard views from in-memory price rows."""
    instruments = ["NVDA", "AMD"]
    benchmark = "NDX"
    tickers = [*instruments, benchmark]
    rows_by_date = {
        ticker: {row["date"]: row for row in series.get(ticker, [])} for ticker in tickers
    }
    dates = sorted(set.intersection(*(set(rows_by_date[ticker]) for ticker in tickers)))
    if not dates:
        raise ValueError("The price series have no common dates.")

    dropped = {ticker: len(series[ticker]) - len(dates) for ticker in tickers}
    messages = list(warnings)
    for ticker, count in dropped.items():
        if count > 5:
            messages.append(f"{ticker}: {count} dates dropped during alignment.")

    # C12 will replace these calculations with the shared analytics functions.
    views = {}
    for period, length in _PERIOD_LENGTHS.items():
        period_dates = dates if length is None else dates[-length:]
        views[period] = _build_view(period_dates, rows_by_date, instruments, benchmark)

    return {
        "source": source_label,
        "mode": mode,
        "interval": "1d",
        "instruments": instruments,
        "benchmark": benchmark,
        "names": NAMES.copy(),
        "dropped_dates": dropped,
        "warnings": messages,
        "views": views,
    }


def _build_view(
    dates: list[str],
    rows_by_date: dict[str, dict[str, Row]],
    instruments: list[str],
    benchmark: str,
) -> dict:
    base_100 = {}
    cumulative = {}
    returns = {}

    for ticker, rows in rows_by_date.items():
        first_close = rows[dates[0]]["close"]
        base_100[ticker] = [
            {"date": date, "value": rows[date]["close"] / first_close * 100} for date in dates
        ]
        cumulative[ticker] = [
            {"date": point["date"], "value": point["value"] - 100} for point in base_100[ticker]
        ]
        returns[ticker] = cumulative[ticker][-1]["value"]

    return {
        "start": dates[0],
        "end": dates[-1],
        "common_dates": len(dates),
        "base_100": base_100,
        "cumulative": cumulative,
        "returns": returns,
        "relative": {ticker: returns[ticker] - returns[benchmark] for ticker in instruments},
    }
