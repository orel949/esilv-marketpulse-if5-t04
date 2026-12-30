"""Offline tests for dashboard components."""

from fake_snapshot import FAKE_SNAPSHOT

from app.components import (
    base100_figure,
    chart_content,
    header,
    kpi_cards,
    metric_selector,
    period_selector,
    relative_figure,
    warnings_banner,
)


def test_header_shows_sample_mode() -> None:
    """The header identifies the source, mode and default period."""
    contents = [child.children for child in header(FAKE_SNAPSHOT).children]

    assert any("Mode: SAMPLE" in text for text in contents)
    assert any("Source: Sample data" in text for text in contents)
    assert any("2026-03-02 to 2026-03-03" in text for text in contents)
    assert any("Frequency: 1d" in text and "Common dates: 2" in text for text in contents)


def test_kpi_cards_have_signed_values_and_colors() -> None:
    """The five cards show signed returns and benchmark gaps."""
    cards = kpi_cards(FAKE_SNAPSHOT["views"]["1Y"], FAKE_SNAPSHOT["names"]).children
    values = [card.children[1] for card in cards]

    assert [value.children for value in values] == [
        "+10.00 %",
        "-2.00 %",
        "+3.00 %",
        "+7.00 pts",
        "-5.00 pts",
    ]
    assert values[0].style["color"] == "#166534"
    assert values[1].style["color"] == "#991b1b"


def test_base100_figure_has_three_traces() -> None:
    """The default chart has one colored line per ticker and labeled axes."""
    figure = base100_figure(FAKE_SNAPSHOT["views"]["1Y"], "base_100")

    assert [trace.name for trace in figure.data] == ["NVDA", "AMD", "NDX"]
    assert len({trace.line.color for trace in figure.data}) == 3
    assert figure.layout.xaxis.title.text == "Date"
    assert figure.layout.yaxis.title.text == "Base 100"


def test_banner_shows_sample_mode() -> None:
    """The banner shows SAMPLE and each warning on its own line."""
    snapshot = {**FAKE_SNAPSHOT, "warnings": ["One date dropped.", "Using the offline demo."]}
    banner = warnings_banner(snapshot)

    assert [child.children for child in banner.children] == [
        "Sample data (SAMPLE)",
        "One date dropped.",
        "Using the offline demo.",
    ]


def test_chart_content_for_short_view() -> None:
    """A missing figure is replaced by a message."""
    assert "Not enough common dates" in chart_content(None).children


def test_relative_figure_has_two_expected_bars() -> None:
    """The chart displays both precomputed gaps in percentage points."""
    figure = relative_figure(FAKE_SNAPSHOT["views"]["1Y"])

    assert len(figure.data) == 1
    assert list(figure.data[0].x) == ["NVDA vs NDX", "AMD vs NDX"]
    assert list(figure.data[0].y) == [7.0, -5.0]
    assert figure.layout.yaxis.title.text == "Percentage points"


def test_selectors_have_the_expected_options_and_defaults() -> None:
    """Both selectors expose the supported inputs and their defaults."""
    period = period_selector()
    metric = metric_selector()

    assert [option["value"] for option in period.options] == ["1M", "3M", "6M", "1Y"]
    assert period.value == "1Y"
    assert [option["value"] for option in metric.options] == ["base_100", "cumulative"]
    assert metric.value == "base_100"


def test_live_mode_can_surface_a_data_warning() -> None:
    """LIVE mode still displays an explicit data warning."""
    snapshot = {**FAKE_SNAPSHOT, "mode": "LIVE", "warnings": ["Data gap"]}
    assert [child.children for child in warnings_banner(snapshot).children] == ["Data gap"]


def test_chart_content_displays_a_figure() -> None:
    """A populated figure is rendered with a Graph component."""
    figure = base100_figure(FAKE_SNAPSHOT["views"]["1Y"], "base_100")
    assert chart_content(figure).figure is figure
