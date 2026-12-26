"""Smoke test for the project structure."""

import analytics
import app
import data


def test_packages_can_be_imported() -> None:
    """The three packages under src/ can be imported."""
    names = [package.__name__ for package in (data, analytics, app)]

    assert names == ["data", "analytics", "app"]
