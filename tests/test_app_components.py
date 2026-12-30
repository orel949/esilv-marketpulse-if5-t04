"""Offline tests for dashboard components."""

from fake_snapshot import FAKE_SNAPSHOT

from app.components import header


def test_header_shows_sample_mode() -> None:
    """The header identifies the source, mode and default period."""
    contents = [child.children for child in header(FAKE_SNAPSHOT).children]

    assert any("Mode: SAMPLE" in text for text in contents)
    assert any("Source: Sample data" in text for text in contents)
    assert any("2026-03-02 to 2026-03-03" in text for text in contents)
    assert any("Frequency: 1d" in text and "Common dates: 2" in text for text in contents)
