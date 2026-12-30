"""Dashboard components and their shared IDs."""

from dash import html

IDS = {
    "header": "header",
    "warnings": "warnings",
    "period-selector": "period-selector",
    "metric-selector": "metric-selector",
    "kpi-row": "kpi-row",
    "main-chart": "main-chart",
    "relative-chart": "relative-chart",
}


def header(snapshot: dict) -> html.Div:
    """Display the title and metadata for the default one-year period."""
    return html.Div(header_details(snapshot, snapshot["views"]["1Y"]), id=IDS["header"])


def header_details(snapshot: dict, view: dict) -> list:
    """Create the header contents for the selected period."""
    names = snapshot["names"]
    instruments = ", ".join(f"{names[ticker]} ({ticker})" for ticker in snapshot["instruments"])
    benchmark = snapshot["benchmark"]
    return [
        html.H1("MarketPulse"),
        html.P(f"{instruments} vs {names[benchmark]} ({benchmark})"),
        html.P(f"Source: {snapshot['source']} | Mode: {snapshot['mode']}"),
        html.P(
            f"Period: {view['start']} to {view['end']} | Frequency: {snapshot['interval']} | "
            f"Common dates: {view['common_dates']}"
        ),
    ]


def kpi_cards(view: dict, names: dict) -> html.Div:
    """Display three period returns and two differences from the benchmark."""
    cards = []
    for ticker, value in view["returns"].items():
        cards.append(_kpi_card(f"{names[ticker]} ({ticker})", value, "%"))
    for ticker, value in view["relative"].items():
        cards.append(_kpi_card(f"{ticker} vs NDX", value, "pts"))
    return html.Div(cards, id=IDS["kpi-row"])


def _kpi_card(label: str, value: float, unit: str) -> html.Div:
    color = "#166534" if value > 0 else "#991b1b" if value < 0 else "#374151"
    return html.Div([html.P(label), html.Strong(f"{value:+.2f} {unit}", style={"color": color})])
