"""Build the dashboard snapshot from the shared data and analytics modules."""

from statistics import StatisticsError

from analytics.align import align_series, dropped_dates
from analytics.performance import relative_performance
from analytics.period import PERIODS, filter_period
from analytics.returns import base_100, cumulative_returns, period_return
from analytics.risk import annualized_volatility, correlation, max_drawdown
from data.source import get_prices
from data.symbols import BENCHMARK, INSTRUMENTS, NAMES

Row = dict
Series = dict[str, list[Row]]


def build_snapshot_from_series(
    series: Series, mode: str, source_label: str, warnings: list[str]
) -> dict:
    """Align the data and assemble the four precomputed dashboard views."""
    aligned = align_series(series)
    dropped = dropped_dates(series, aligned)
    messages = list(warnings)
    for ticker, count in dropped.items():
        if count > 5:
            messages.append(f"{ticker}: {count} dates dropped during alignment.")

    return {
        "source": source_label,
        "mode": mode,
        "interval": "1d",
        "instruments": list(INSTRUMENTS),
        "benchmark": BENCHMARK,
        "names": NAMES.copy(),
        "dropped_dates": dropped,
        "warnings": messages,
        "views": {period: _build_view(filter_period(aligned, period)) for period in PERIODS},
    }


def _build_view(series: Series) -> dict:
    rows = series[BENCHMARK]
    view = {
        "start": rows[0]["date"] if rows else None,
        "end": rows[-1]["date"] if rows else None,
        "common_dates": len(rows),
        "base_100": {},
        "cumulative": {},
        "returns": {},
        "relative": {},
    }
    if len(rows) < 2:
        return view

    returns = {ticker: period_return(ticker_rows) for ticker, ticker_rows in series.items()}
    view.update(
        {
            "base_100": {ticker: base_100(ticker_rows) for ticker, ticker_rows in series.items()},
            "cumulative": {
                ticker: cumulative_returns(ticker_rows) for ticker, ticker_rows in series.items()
            },
            "returns": returns,
            "relative": {
                ticker: relative_performance(returns[ticker], returns[BENCHMARK])
                for ticker in INSTRUMENTS
            },
        }
    )
    if len(rows) >= 3:
        view["risk"] = {
            ticker: {
                "volatility": annualized_volatility(ticker_rows),
                "max_drawdown": max_drawdown(ticker_rows),
            }
            for ticker, ticker_rows in series.items()
        }
        view["correlation"] = {}
        for ticker in INSTRUMENTS:
            try:
                view["correlation"][ticker] = correlation(series[ticker], rows)
            except StatisticsError:
                # Pearson correlation is undefined when either return series is constant.
                view["correlation"][ticker] = None
    return view


def build_snapshot(source: str = "yahoo") -> dict:
    """Load prices through the shared source selector and build the snapshot."""
    series, mode, warnings = get_prices(source)
    label = "Sample data" if mode == "SAMPLE" else "Yahoo Finance"
    return build_snapshot_from_series(series, mode, label, warnings)
