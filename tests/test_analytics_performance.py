"""Tests for the relative performance."""

import pytest

from analytics.performance import relative_performance


@pytest.mark.parametrize(
    ("instrument_return", "benchmark_return", "expected"),
    [
        (-2.0, -5.0, 3.0),
        (10.0, 15.0, -5.0),
        (4.0, 4.0, 0.0),
    ],
)
def test_relative_performance_in_points(instrument_return, benchmark_return, expected):
    """A positive gap means that the instrument did better than the benchmark."""
    assert relative_performance(instrument_return, benchmark_return) == pytest.approx(expected)
