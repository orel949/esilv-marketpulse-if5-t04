"""Yahoo Finance access and conversion to canonical rows."""

import pandas as pd
import yfinance as yf

from data.errors import DataUnavailableError
from data.symbols import TICKERS, YAHOO_SYMBOLS

PRICE_COLUMNS: tuple[str, ...] = ("Open", "High", "Low", "Close")


def normalize_history(history: pd.DataFrame, ticker: str) -> list[dict]:
    """Convert a Yahoo Finance price history into canonical rows sorted by date.

    Rows with a missing price are dropped; a missing volume becomes 0.
    """
    if ticker not in TICKERS:
        raise ValueError(f"Unknown ticker: {ticker}")
    missing = [column for column in (*PRICE_COLUMNS, "Volume") if column not in history.columns]
    if missing:
        raise ValueError(f"Missing Yahoo columns for {ticker}: {', '.join(missing)}")

    clean = history.dropna(subset=list(PRICE_COLUMNS)).sort_index()
    rows = []
    for timestamp, values in clean.iterrows():
        volume = values["Volume"]
        rows.append(
            {
                "date": timestamp.strftime("%Y-%m-%d"),
                "ticker": ticker,
                "open": float(values["Open"]),
                "high": float(values["High"]),
                "low": float(values["Low"]),
                "close": float(values["Close"]),
                "volume": 0 if pd.isna(volume) else int(volume),
            }
        )
    return rows


def fetch_yahoo_prices(ticker: str, period: str = "1y", interval: str = "1d") -> list[dict]:
    """Download adjusted daily prices for one internal ticker from Yahoo Finance."""
    if ticker not in TICKERS:
        raise ValueError(f"Unknown ticker: {ticker}")
    try:
        history = yf.Ticker(YAHOO_SYMBOLS[ticker]).history(
            period=period, interval=interval, auto_adjust=True
        )
    except Exception as error:
        raise DataUnavailableError(f"Yahoo Finance request failed for {ticker}: {error}") from error
    if history is None or history.empty:
        raise DataUnavailableError(f"No Yahoo Finance data for {ticker}")
    return normalize_history(history, ticker)


def fetch_universe(period: str = "1y") -> dict[str, list[dict]]:
    """Download every ticker of the universe; raise if at least one of them fails."""
    series: dict[str, list[dict]] = {}
    failed: list[str] = []
    for ticker in TICKERS:
        try:
            series[ticker] = fetch_yahoo_prices(ticker, period=period)
        except DataUnavailableError:
            failed.append(ticker)
    if failed:
        raise DataUnavailableError(f"Failed tickers: {', '.join(failed)}")
    return series
