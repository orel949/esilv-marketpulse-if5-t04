"""Offline sample dataset used by the tests and for demos without a network."""

import csv
from pathlib import Path

SAMPLE_PATH: Path = Path(__file__).resolve().parents[2] / "data" / "sample" / "prices_sample.csv"


def load_sample_prices(path: Path = SAMPLE_PATH) -> dict[str, list[dict]]:
    """Read the sample CSV and return canonical rows grouped by ticker, sorted by date."""
    series: dict[str, list[dict]] = {}
    with Path(path).open(newline="", encoding="utf-8") as file:
        for record in csv.DictReader(file):
            row = {
                "date": record["date"],
                "ticker": record["ticker"],
                "open": float(record["open"]),
                "high": float(record["high"]),
                "low": float(record["low"]),
                "close": float(record["close"]),
                "volume": int(record["volume"]),
            }
            series.setdefault(row["ticker"], []).append(row)
    for rows in series.values():
        rows.sort(key=lambda row: row["date"])
    return series
