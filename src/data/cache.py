"""Local CSV cache of the last downloaded prices (data/raw/, ignored by Git)."""

import csv
from pathlib import Path

from data.symbols import TICKERS

CACHE_DIR: Path = Path("data/raw")
COLUMNS: tuple[str, ...] = ("date", "ticker", "open", "high", "low", "close", "volume")


def save_cache(series: dict[str, list[dict]], directory: Path = CACHE_DIR) -> Path:
    """Write one CSV file per ticker in directory and return the directory."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for ticker, rows in series.items():
        with (directory / f"{ticker}.csv").open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=COLUMNS)
            writer.writeheader()
            for row in rows:
                writer.writerow({column: row[column] for column in COLUMNS})
    return directory


def load_cache(directory: Path = CACHE_DIR) -> dict[str, list[dict]] | None:
    """Read the cached CSV files back; return None if a ticker file is missing."""
    directory = Path(directory)
    series: dict[str, list[dict]] = {}
    for ticker in TICKERS:
        path = directory / f"{ticker}.csv"
        if not path.exists():
            return None
        with path.open(newline="", encoding="utf-8") as file:
            series[ticker] = [
                {
                    "date": record["date"],
                    "ticker": record["ticker"],
                    "open": float(record["open"]),
                    "high": float(record["high"]),
                    "low": float(record["low"]),
                    "close": float(record["close"]),
                    "volume": int(record["volume"]),
                }
                for record in csv.DictReader(file)
            ]
    return series
