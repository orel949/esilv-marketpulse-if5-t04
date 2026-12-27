"""Data quality checks on canonical rows."""

from datetime import datetime

from data.symbols import TICKERS

REQUIRED_KEYS: tuple[str, ...] = ("date", "ticker", "open", "high", "low", "close", "volume")
PRICE_KEYS: tuple[str, ...] = ("open", "high", "low", "close")


def _is_valid_date(value: object) -> bool:
    """Return True if value is a string in the YYYY-MM-DD format."""
    if not isinstance(value, str):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return False
    return True


def validate_rows(rows: list[dict]) -> list[str]:
    """Return one message per quality problem found in a list of rows (empty list if valid)."""
    problems: list[str] = []
    seen: set[tuple[str, str]] = set()
    for index, row in enumerate(rows):
        where = f"row {index}"
        missing = [key for key in REQUIRED_KEYS if key not in row]
        if missing:
            problems.append(f"{where}: missing keys {', '.join(missing)}")
            continue
        if row["ticker"] not in TICKERS:
            problems.append(f"{where}: unknown ticker {row['ticker']}")
        if not _is_valid_date(row["date"]):
            problems.append(f"{where}: malformed date {row['date']!r}")
        for key in PRICE_KEYS:
            if row[key] <= 0:
                problems.append(f"{where}: {key} must be positive, got {row[key]}")
        if row["high"] < row["low"]:
            problems.append(f"{where}: high {row['high']} is lower than low {row['low']}")
        if row["volume"] < 0:
            problems.append(f"{where}: negative volume {row['volume']}")
        key = (row["ticker"], row["date"])
        if key in seen:
            problems.append(f"{where}: duplicate date {row['date']} for {row['ticker']}")
        seen.add(key)
    return problems


def validate_series(series: dict[str, list[dict]]) -> list[str]:
    """Check every ticker of the universe; report missing or empty series and row problems."""
    problems: list[str] = []
    for ticker in TICKERS:
        rows = series.get(ticker)
        if not rows:
            problems.append(f"{ticker}: empty series")
            continue
        problems.extend(f"{ticker} {message}" for message in validate_rows(rows))
    return problems
