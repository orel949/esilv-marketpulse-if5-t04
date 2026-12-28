"""Provide a hand-built dashboard snapshot for offline tests."""

from copy import deepcopy

_FIRST_DATE = "2026-03-02"
_LAST_DATE = "2026-03-03"

_VIEW = {
    "start": _FIRST_DATE,
    "end": _LAST_DATE,
    "common_dates": 2,
    "base_100": {
        "NVDA": [{"date": _FIRST_DATE, "value": 100.0}, {"date": _LAST_DATE, "value": 110.0}],
        "AMD": [{"date": _FIRST_DATE, "value": 100.0}, {"date": _LAST_DATE, "value": 98.0}],
        "NDX": [{"date": _FIRST_DATE, "value": 100.0}, {"date": _LAST_DATE, "value": 103.0}],
    },
    "cumulative": {
        "NVDA": [{"date": _FIRST_DATE, "value": 0.0}, {"date": _LAST_DATE, "value": 10.0}],
        "AMD": [{"date": _FIRST_DATE, "value": 0.0}, {"date": _LAST_DATE, "value": -2.0}],
        "NDX": [{"date": _FIRST_DATE, "value": 0.0}, {"date": _LAST_DATE, "value": 3.0}],
    },
    "returns": {"NVDA": 10.0, "AMD": -2.0, "NDX": 3.0},
    "relative": {"NVDA": 7.0, "AMD": -5.0},
}

FAKE_SNAPSHOT = {
    "source": "Sample data",
    "mode": "SAMPLE",
    "interval": "1d",
    "instruments": ["NVDA", "AMD"],
    "benchmark": "NDX",
    "names": {"NVDA": "NVIDIA Corp.", "AMD": "Advanced Micro Devices", "NDX": "NASDAQ-100"},
    "dropped_dates": {"NVDA": 0, "AMD": 0, "NDX": 0},
    "warnings": [],
    "views": {period: deepcopy(_VIEW) for period in ("1M", "3M", "6M", "1Y")},
}
