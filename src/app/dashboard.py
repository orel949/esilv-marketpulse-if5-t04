"""Create and run the initial MarketPulse dashboard."""

import os

from dash import Dash, html

from app.components import IDS
from app.snapshot import build_snapshot_from_series
from data.sample import load_sample_prices


def create_app(snapshot: dict) -> Dash:
    """Create the dashboard layout from a precomputed snapshot."""
    mode = snapshot["mode"]
    app = Dash(__name__, title="MarketPulse")
    app.layout = html.Main(
        [
            html.Div([html.H1("MarketPulse"), html.P(f"Mode: {mode}")], id=IDS["header"]),
            html.Div(id=IDS["warnings"]),
            html.Div(id=IDS["period-selector"]),
            html.Div(id=IDS["metric-selector"]),
            html.Div(id=IDS["kpi-row"]),
            html.Div(id=IDS["main-chart"]),
            html.Div(id=IDS["relative-chart"]),
        ]
    )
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
