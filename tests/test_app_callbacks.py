"""Offline tests for the dashboard callbacks."""

from copy import deepcopy

from fake_snapshot import FAKE_SNAPSHOT

from app.callbacks import update_view
from app.components import IDS
from app.dashboard import create_app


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


def test_update_view_hides_values_when_period_is_too_short() -> None:
    """The period metadata survives while cards and charts are omitted."""
    snapshot = deepcopy(FAKE_SNAPSHOT)
    snapshot["views"]["1M"]["common_dates"] = 1

    details, cards, figure, relative = update_view(snapshot, "1M", "base_100")

    assert any("Common dates: 1" in item.children for item in details)
    assert cards == []
    assert figure is relative is None


def test_dashboard_updates_both_charts_from_both_controls() -> None:
    """Dash registers both selectors and returns updated figures through its HTTP endpoint."""
    app = create_app(FAKE_SNAPSHOT)
    client = app.server.test_client()
    (callback,) = client.get("/_dash-dependencies").get_json()
    assert [item["id"] for item in callback["inputs"]] == [
        IDS["period-selector"],
        IDS["metric-selector"],
    ]

    response = client.post(
        "/_dash-update-component",
        json={
            "output": callback["output"],
            "outputs": [
                {"id": IDS[key], "property": "children"}
                for key in ("header", "kpi-row", "main-chart", "relative-chart")
            ],
            "inputs": [
                {"id": IDS["period-selector"], "property": "value", "value": "1M"},
                {"id": IDS["metric-selector"], "property": "value", "value": "cumulative"},
            ],
            "state": [],
            "changedPropIds": [f"{IDS['metric-selector']}.value"],
        },
    )

    assert response.status_code == 200
    output = response.get_json()["response"]
    figure = output[IDS["main-chart"]]["children"]["props"]["figure"]
    assert figure["layout"]["yaxis"]["title"]["text"] == "Cumulative return (%)"
    relative = output[IDS["relative-chart"]]["children"]["props"]["figure"]
    assert relative["data"][0]["y"] == [7.0, -5.0]
