"""Investment universe of MarketPulse: two instruments and one benchmark index."""

INSTRUMENTS: tuple[str, ...] = ("NVDA", "AMD")
BENCHMARK: str = "NDX"
TICKERS: tuple[str, ...] = (*INSTRUMENTS, BENCHMARK)

NAMES: dict[str, str] = {
    "NVDA": "NVIDIA Corp.",
    "AMD": "Advanced Micro Devices",
    "NDX": "NASDAQ-100",
}

# Yahoo Finance symbols: used only inside src/data/.
YAHOO_SYMBOLS: dict[str, str] = {
    "NVDA": "NVDA",
    "AMD": "AMD",
    "NDX": "^NDX",
}
