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
from app.snapshot import build_snapshot


def create_app(snapshot: dict) -> Dash:
    """Create the dashboard layout from a precomputed snapshot."""
    _, cards, figure, relative = update_view(snapshot, "1Y", "base_100")
    app = Dash(__name__, title="MarketPulse")
    app.layout = html.Main(
        [
            header(snapshot),
            warnings_banner(snapshot),
            html.Section(
                [
                    html.Div([html.Strong("Period"), period_selector()]),
                    html.Div([html.Strong("Metric"), metric_selector()]),
                ],
                style={
                    "display": "flex",
                    "flexWrap": "wrap",
                    "gap": "1.5rem",
                    "padding": "1rem 0",
                },
            ),
            html.Div(
                cards,
                id=IDS["kpi-row"],
                style={
                    "display": "grid",
                    "gridTemplateColumns": "repeat(auto-fit, minmax(160px, 1fr))",
                    "gap": "0.75rem",
                },
            ),
            html.Section(
                [
                    html.Div(chart_content(figure), id=IDS["main-chart"], style={"minWidth": 0}),
                    html.Div(
                        chart_content(relative), id=IDS["relative-chart"], style={"minWidth": 0}
                    ),
                ],
                style={
                    "display": "grid",
                    "gridTemplateColumns": "repeat(auto-fit, minmax(min(100%, 400px), 1fr))",
                    "gap": "1rem",
                    "marginTop": "1.25rem",
                },
            ),
        ],
        style={
            "maxWidth": "1280px",
            "margin": "0 auto",
            "padding": "1.25rem",
            "fontFamily": "system-ui, sans-serif",
            "color": "#111827",
        },
    )
    register_callbacks(app, snapshot)
    return app


def main() -> None:
    """Start the dashboard locally with the selected data source."""
    source = os.environ.get("MARKETPULSE_SOURCE", "yahoo")
    snapshot = build_snapshot(source)
    create_app(snapshot).run(host="127.0.0.1", port=8050, debug=False)


if __name__ == "__main__":
    main()
