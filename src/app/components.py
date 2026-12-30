"""Dashboard components and their shared IDs."""

import plotly.graph_objects as go
from dash import dcc, html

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
        html.H1("MarketPulse", style={"marginBottom": "0.25rem", "fontSize": "2rem"}),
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
    return html.Div(
        [
            html.P(label, style={"marginTop": 0}),
            html.Strong(f"{value:+.2f} {unit}", style={"color": color, "fontSize": "1.3rem"}),
        ],
        style={"padding": "0.75rem", "border": "1px solid #e5e7eb", "borderRadius": "0.5rem"},
    )


def base100_figure(view: dict, metric: str) -> go.Figure:
    """Create the price-performance chart from the selected snapshot series."""
    labels = {"base_100": "Base 100", "cumulative": "Cumulative return (%)"}
    colors = {"NVDA": "#166534", "AMD": "#991b1b", "NDX": "#1d4ed8"}
    figure = go.Figure()
    for ticker, points in view[metric].items():
        figure.add_scatter(
            x=[point["date"] for point in points],
            y=[point["value"] for point in points],
            name=ticker,
            mode="lines",
            line={"color": colors[ticker]},
        )
    figure.update_layout(
        title=labels[metric],
        xaxis_title="Date",
        yaxis_title=labels[metric],
        showlegend=True,
        legend={"orientation": "h"},
        template="plotly_white",
    )
    return figure


def period_selector() -> dcc.RadioItems:
    """Create the period control with the one-year view selected."""
    return dcc.RadioItems(
        id=IDS["period-selector"],
        options=[{"label": period, "value": period} for period in ("1M", "3M", "6M", "1Y")],
        value="1Y",
        inline=True,
    )


def metric_selector() -> dcc.RadioItems:
    """Create the display control with base 100 selected."""
    return dcc.RadioItems(
        id=IDS["metric-selector"],
        options=[
            {"label": "Base 100", "value": "base_100"},
            {"label": "Cumulative return", "value": "cumulative"},
        ],
        value="base_100",
        inline=True,
    )


def warnings_banner(snapshot: dict) -> html.Div:
    """Show the source mode when needed and display every data warning."""
    messages = []
    if snapshot["mode"] != "LIVE":
        label = {"SAMPLE": "Sample data (SAMPLE)", "CACHE": "Cached data (CACHE)"}
        messages.append(label.get(snapshot["mode"], snapshot["mode"]))
    messages.extend(snapshot["warnings"])
    style = {"backgroundColor": "#ffedd5", "color": "#7c2d12", "padding": "0.75rem"}
    return html.Div(
        [html.Div(message) for message in messages],
        id=IDS["warnings"],
        role="status",
        style=style if messages else {},
    )


def chart_content(figure: go.Figure | None) -> dcc.Graph | html.P:
    """Show the chart or explain that the selected period lacks data."""
    if figure is None:
        return html.P("Not enough common dates to display this chart.")
    return dcc.Graph(figure=figure)


def relative_figure(view: dict) -> go.Figure:
    """Plot each instrument's precomputed gap to NDX in percentage points."""
    gaps = view["relative"]
    colors = [
        "#166534" if value > 0 else "#991b1b" if value < 0 else "#374151" for value in gaps.values()
    ]
    figure = go.Figure(
        go.Bar(
            x=[f"{ticker} vs NDX" for ticker in gaps],
            y=list(gaps.values()),
            marker_color=colors,
        )
    )
    figure.update_layout(
        title="Relative performance vs NDX",
        xaxis_title="Comparison",
        yaxis_title="Percentage points",
        showlegend=False,
        template="plotly_white",
    )
    return figure
