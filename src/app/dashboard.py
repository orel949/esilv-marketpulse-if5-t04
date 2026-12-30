"""Create and run the initial MarketPulse dashboard."""

import os

from dash import Dash, dcc, html

from app.callbacks import register_callbacks
from app.components import IDS, base100_figure, header, kpi_cards, period_selector
from app.snapshot import build_snapshot_from_series
from data.sample import load_sample_prices


def create_app(snapshot: dict) -> Dash:
    """Create the dashboard layout from a precomputed snapshot."""
    view = snapshot["views"]["1Y"]
    app = Dash(__name__, title="MarketPulse")
    app.layout = html.Main(
        [
            header(snapshot),
            html.Div(id=IDS["warnings"]),
            period_selector(),
            html.Div(id=IDS["metric-selector"]),
            kpi_cards(view, snapshot["names"]),
            html.Div(dcc.Graph(figure=base100_figure(view, "base_100")), id=IDS["main-chart"]),
            html.Div(id=IDS["relative-chart"]),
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
