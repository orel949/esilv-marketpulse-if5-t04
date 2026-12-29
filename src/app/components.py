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
