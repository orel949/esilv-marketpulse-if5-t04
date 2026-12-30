"""Offline tests for dashboard components."""

from fake_snapshot import FAKE_SNAPSHOT

from app.components import header, kpi_cards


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
