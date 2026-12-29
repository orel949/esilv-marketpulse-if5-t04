"""Tests for the alignment of the series."""

from copy import deepcopy

import pytest

from analytics.align import align_series, dropped_dates


def test_align_keeps_common_dates_sorted(three_series):
    """AMD has no row on 2026-03-04, so 3 dates are kept for every ticker."""
    three_series["NVDA"].reverse()

    aligned = align_series(three_series)

    assert set(aligned) == {"NVDA", "AMD", "NDX"}
    for rows in aligned.values():
        assert [row["date"] for row in rows] == ["2026-03-02", "2026-03-03", "2026-03-05"]


def test_align_raises_on_empty_series(empty_series):
    """Empty series cannot be aligned."""
    with pytest.raises(ValueError, match="Empty series"):
        align_series(empty_series)


def test_align_raises_when_one_series_is_empty(three_series):
    """One empty series is enough to raise, and the message names the ticker."""
    three_series["AMD"] = []

    with pytest.raises(ValueError, match="AMD"):
        align_series(three_series)


def test_align_raises_without_common_dates(no_common_dates):
    """Series without any shared date cannot be aligned."""
    with pytest.raises(ValueError, match="No common date"):
        align_series(no_common_dates)


def test_align_does_not_modify_input(three_series):
    """The input series are left unchanged."""
    before = deepcopy(three_series)

    align_series(three_series)

    assert three_series == before


def test_dropped_dates_counts_per_ticker(three_series):
    """2026-03-04 is removed from NVDA and NDX because AMD does not have it."""
    aligned = align_series(three_series)

    assert dropped_dates(three_series, aligned) == {"NVDA": 1, "AMD": 0, "NDX": 1}


def test_dropped_dates_is_zero_when_dates_match(three_series):
    """Nothing is dropped when the series are already aligned."""
    aligned = align_series(three_series)

    assert dropped_dates(aligned, align_series(aligned)) == {"NVDA": 0, "AMD": 0, "NDX": 0}
