"""Yahoo Finance access and conversion to canonical rows."""

import pandas as pd

from data.symbols import TICKERS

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
