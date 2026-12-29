"""Tests for the initial dashboard layout."""

from dash.development.base_component import Component
from fake_snapshot import FAKE_SNAPSHOT

from app.components import IDS
from app.dashboard import create_app


def _layout_ids(component: Component) -> set[str]:
    """Collect IDs from the layout and its descendants."""
    component_id = getattr(component, "id", None)
    ids = {component_id} if isinstance(component_id, str) else set()
    children = getattr(component, "children", None)
    if not isinstance(children, (list, tuple)):
        children = [children]
    for child in children:
        if isinstance(child, Component):
            ids.update(_layout_ids(child))
    return ids


def test_layout_contains_all_ids() -> None:
    """The layout contains a component for every ID required by the dashboard."""
    app = create_app(FAKE_SNAPSHOT)

    assert set(IDS.values()) <= _layout_ids(app.layout)
