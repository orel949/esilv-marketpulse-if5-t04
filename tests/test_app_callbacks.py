"""Offline tests for the dashboard callbacks."""

from copy import deepcopy

from fake_snapshot import FAKE_SNAPSHOT

from app.callbacks import update_view


def test_update_view_uses_dates_for_selected_period() -> None:
    """The chart uses the precomputed dates from the requested view."""
    snapshot = deepcopy(FAKE_SNAPSHOT)
    view = snapshot["views"]["1M"]
    points = [{"date": date, "value": 100.0} for date in ("2026-02-02", "2026-02-03")]
    view["base_100"] = {ticker: points for ticker in view["base_100"]}

    _, _, figure, _ = update_view(snapshot, "1M", "base_100")

    assert list(figure.data[0].x) == ["2026-02-02", "2026-02-03"]


def test_update_view_switches_metric() -> None:
    """The chosen metric changes both the chart values and its axis label."""
    _, _, base, _ = update_view(FAKE_SNAPSHOT, "1Y", "base_100")
    _, _, cumulative, _ = update_view(FAKE_SNAPSHOT, "1Y", "cumulative")

    assert base.layout.yaxis.title.text == "Base 100"
    assert cumulative.layout.yaxis.title.text == "Cumulative return (%)"
    assert list(base.data[0].y) == [100.0, 110.0]
    assert list(cumulative.data[0].y) == [0.0, 10.0]
