"""Tests for layout.py (SPEC v0.0.3 §11)."""

import glob

from app import app


REQUIRED_IDS = {
    "team",
    "season-start",
    "season-end",
    "outflow-basis",
    "separate-fa",
    "names",
    "btn-guide",
    "close-guide",
    "flow-map",
    "flow-map-status",
    "flow-view",
    "branding",
    "side-panel",
    "guide-body",
    "metric",
    "per-1m",
}


def _walk_ids(component):
    ids = set()
    if hasattr(component, "id") and component.id:
        ids.add(component.id)
    children = getattr(component, "children", None)
    if children is not None:
        if not isinstance(children, (list, tuple)):
            children = [children]
        for child in children:
            if child is not None:
                ids |= _walk_ids(child)
    return ids


def test_layout_ids_present():
    found = _walk_ids(app.layout)
    for rid in sorted(REQUIRED_IDS):
        assert rid in found, f"Missing required id: {rid}"
    assert "under-panel" not in found, "under-panel should have been removed"


def test_no_old_libraries():
    py_files = glob.glob("salaries_terminal/**/*.py", recursive=True) + ["app.py"]
    for path in py_files:
        with open(path, encoding="utf-8") as f:
            content = f.read()
        assert "dash_cytoscape" not in content, f"{path} contains dash_cytoscape"
        assert "dash_mantine_components" not in content, f"{path} contains dash_mantine_components"