"""Choice of the data source with a fallback: Yahoo Finance, then local cache, then sample data."""

from data import cache, sample, yahoo
from data.errors import DataUnavailableError

SOURCES: tuple[str, ...] = ("yahoo", "sample")


def get_prices(source: str = "yahoo") -> tuple[dict[str, list[dict]], str, list[str]]:
    """Return (series, mode, warnings) where mode is LIVE, CACHE or SAMPLE."""
    if source not in SOURCES:
        raise ValueError(f"Unknown source: {source}. Expected one of: {', '.join(SOURCES)}")
    if source == "sample":
        return sample.load_sample_prices(), "SAMPLE", []

    try:
        series = yahoo.fetch_universe()
    except DataUnavailableError as error:
        cached = cache.load_cache()
        if cached is not None:
            return cached, "CACHE", [f"Yahoo Finance unavailable ({error}): cached data shown."]
        return (
            sample.load_sample_prices(),
            "SAMPLE",
            [f"Yahoo Finance unavailable ({error}): sample data shown, not real prices."],
        )
    cache.save_cache(series)
    return series, "LIVE", []
