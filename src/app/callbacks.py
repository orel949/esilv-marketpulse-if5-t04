"""Connect the dashboard controls to the views in a snapshot."""

from dash import Dash, Input, Output, dcc

from app.components import IDS, base100_figure, header_details, kpi_cards


def update_view(snapshot: dict, period: str, metric: str) -> tuple:
    """Select the period and return the components and figure for that view."""
    view = snapshot["views"][period]
    return (
        header_details(snapshot, view),
        kpi_cards(view, snapshot["names"]).children,
        base100_figure(view, metric),
    )


def register_callbacks(app: Dash, snapshot: dict) -> None:
    """Refresh the dashboard when the period or metric changes."""

    @app.callback(
        Output(IDS["header"], "children"),
        Output(IDS["kpi-row"], "children"),
        Output(IDS["main-chart"], "children"),
        Input(IDS["period-selector"], "value"),
        Input(IDS["metric-selector"], "value"),
    )
    def refresh(period: str, metric: str) -> tuple:
        details, cards, figure = update_view(snapshot, period, metric)
        return details, cards, dcc.Graph(figure=figure)
