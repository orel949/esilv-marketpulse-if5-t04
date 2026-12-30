"""Create and run the initial MarketPulse dashboard."""

import os

from dash import Dash, html

from app.callbacks import register_callbacks, update_view
from app.components import (
    IDS,
    chart_content,
    header,
    metric_selector,
    period_selector,
    warnings_banner,
)
from app.snapshot import build_snapshot_from_series
from data.sample import load_sample_prices


def create_app(snapshot: dict) -> Dash:
    """Create the dashboard layout from a precomputed snapshot."""
    _, cards, figure, relative = update_view(snapshot, "1Y", "base_100")
    app = Dash(__name__, title="MarketPulse")
    app.layout = html.Main(
        [
            header(snapshot),
            warnings_banner(snapshot),
            period_selector(),
            metric_selector(),
            html.Div(cards, id=IDS["kpi-row"]),
            html.Div(chart_content(figure), id=IDS["main-chart"]),
            html.Div(chart_content(relative), id=IDS["relative-chart"]),
        ]
    )
    register_callbacks(app, snapshot)
    return app


def main() -> None:
    """Start the dashboard locally with offline sample data."""
    source = os.environ.get("MARKETPULSE_SOURCE", "sample")
    if source != "sample":
        raise SystemExit("Only sample data is available for now. Use: bash scripts/run.sh sample")

    snapshot = build_snapshot_from_series(load_sample_prices(), "SAMPLE", "Sample data", [])
    create_app(snapshot).run(host="127.0.0.1", port=8050, debug=False)


if __name__ == "__main__":
    main()
