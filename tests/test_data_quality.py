"""Tests for the data quality checks."""

import pytest

from data.quality import validate_rows, validate_series


def make_row(**changes):
    """Build a valid canonical row, with optional changes."""
    row = {
        "date": "2026-03-02",
        "ticker": "NVDA",
        "open": 100.0,
        "high": 101.0,
        "low": 99.0,
        "close": 100.5,
        "volume": 1000,
    }
    row.update(changes)
    return row


def test_valid_rows_have_no_problem():
    rows = [make_row(), make_row(date="2026-03-03")]

    assert validate_rows(rows) == []


@pytest.mark.parametrize(
    ("row", "expected"),
    [
        ({k: v for k, v in make_row().items() if k != "close"}, "missing keys close"),
        (make_row(close=-1.0), "close must be positive"),
        (make_row(open=0.0), "open must be positive"),
        (make_row(high=98.0), "lower than low"),
        (make_row(date="2026/03/02"), "malformed date"),
        (make_row(ticker="AAPL"), "unknown ticker AAPL"),
        (make_row(volume=-5), "negative volume"),
    ],
)
def test_validate_rows_detects_each_problem(row, expected):
    problems = validate_rows([row])

    assert any(expected in problem for problem in problems)


def test_validate_rows_detects_duplicate_dates():
    problems = validate_rows([make_row(), make_row()])

    assert any("duplicate date 2026-03-02" in problem for problem in problems)


def test_validate_series_reports_empty_and_missing_series():
    problems = validate_series({"NVDA": [make_row()], "AMD": []})

    assert "AMD: empty series" in problems
    assert "NDX: empty series" in problems


def test_validate_series_prefixes_row_problems_with_ticker():
    series = {
        "NVDA": [make_row()],
        "AMD": [make_row(ticker="AMD", close=-1.0)],
        "NDX": [make_row(ticker="NDX", volume=0)],
    }

    problems = validate_series(series)

    assert len(problems) == 1
    assert problems[0].startswith("AMD row 0")
