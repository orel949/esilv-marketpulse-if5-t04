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

    _, _, figure = update_view(snapshot, "1M", "base_100")

    assert list(figure.data[0].x) == ["2026-02-02", "2026-02-03"]
