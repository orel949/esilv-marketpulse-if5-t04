"""Connect the dashboard controls to the views in a snapshot."""

from dash import Dash, Input, Output

from app.components import IDS, base100_figure, chart_content, header_details, kpi_cards


def update_view(snapshot: dict, period: str, metric: str) -> tuple:
    """Select the period and return the components and figure for that view."""
    view = snapshot["views"][period]
    details = header_details(snapshot, view)
    if view["common_dates"] < 2:
        return details, [], None
    return details, kpi_cards(view, snapshot["names"]).children, base100_figure(view, metric)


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
        return details, cards, chart_content(figure)
