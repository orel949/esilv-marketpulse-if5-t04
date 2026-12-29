"""Comparison of an instrument with its benchmark."""


def relative_performance(instrument_return: float, benchmark_return: float) -> float:
    """Return the gap between two returns, in percentage points."""
    return instrument_return - benchmark_return
