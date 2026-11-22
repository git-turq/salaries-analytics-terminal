"""Structure tests for elements.py (SPEC section 14).

Phase 2: base map structure checks.
Phase 3: expand/focus tests will go here.
"""

from salaries_terminal.data import load_tables
from salaries_terminal.flows import compute_flow_view
from salaries_terminal.elements import build_elements

tables = load_tables()
view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
ui_state = {"expanded": None, "focus": None}


def _nodes(elements):
    """Return elements that are nodes (no 'source' in data)."""
    return [el for el in elements if "source" not in el["data"]]


def _edges(elements):
    """Return elements that are edges (have 'source' in data)."""
    return [el for el in elements if "source" in el["data"]]


def test_unique_node_ids():
    """All node ids must be unique."""
    elems = build_elements(view, "Per $1M", ui_state)
    node_ids = [n["data"]["id"] for n in _nodes(elems)]
    assert len(node_ids) == len(set(node_ids)), \
        f"Duplicate node ids: {[i for i in node_ids if node_ids.count(i) > 1]}"


def test_edge_sources_targets_exist():
    """Every edge's source and target must reference an existing node id."""
    elems = build_elements(view, "Per $1M", ui_state)
    node_ids = {n["data"]["id"] for n in _nodes(elems)}
    for edge in _edges(elems):
        d = edge["data"]
        assert d["source"] in node_ids, \
            f"Edge {d['id']}: source {d['source']} not found among nodes"
        assert d["target"] in node_ids, \
            f"Edge {d['id']}: target {d['target']} not found among nodes"


def test_team_label_per_1m_in_pct_mode():
    """In '% of team' mode the team label contains 'per $1M' and no '%'."""
    elems = build_elements(view, "% of team", ui_state)
    team_node = next(n for n in _nodes(elems) if n["data"]["id"] == "team")
    label = team_node["data"]["label"]
    assert "per $1M" in label, \
        f"Team label in % mode should contain 'per $1M', got: {label!r}"
    assert "%" not in label, \
        f"Team label in % mode should not contain '%', got: {label!r}"


# Phase 3: expand/focus tests


def test_expand_in_nba_adds_children_and_magnifier():
    """Expanding in:NBA adds 7 child nodes and 1 magnifier."""
    ui_state = {"expanded": "in:NBA", "focus": None}
    elems = build_elements(view, "Per $1M", ui_state)
    node_list = _nodes(elems)
    children = [n for n in node_list if n["data"]["kind"] == "child"]
    magnifiers = [n for n in node_list if n["data"]["kind"] == "magnifier"]
    assert len(children) == 7, f"Expected 7 child nodes, got {len(children)}"
    assert len(magnifiers) == 1, f"Expected 1 magnifier, got {len(magnifiers)}"
    assert magnifiers[0]["data"]["id"] == "mag:in:NBA", \
        f"Expected magnifier id 'mag:in:NBA', got {magnifiers[0]['data']['id']!r}"


def test_focus_in_nba_omits_team_has_ghost():
    """Focus on in:NBA gives no team node, exactly 1 ghost, and only in:NBA
    plus its children otherwise."""
    ui_state = {"expanded": "in:NBA", "focus": "in:NBA"}
    elems = build_elements(view, "Per $1M", ui_state)
    node_list = _nodes(elems)
    team_nodes = [n for n in node_list if n["data"]["id"] == "team"]
    ghosts = [n for n in node_list if n["data"]["kind"] == "ghost"]
    other_groups = [
        n for n in node_list
        if n["data"]["kind"] == "group" and n["data"]["id"] != "in:NBA"
    ]
    assert len(team_nodes) == 0, f"Expected no team node, found: {[n['data']['id'] for n in team_nodes]}"
    assert len(ghosts) == 1, f"Expected exactly 1 ghost, got {len(ghosts)}"
    assert len(other_groups) == 0, \
        f"Expected no other groups in focus mode, found: {[n['data']['id'] for n in other_groups]}"
    # Verify the focused group itself is present
    group_ids = [n["data"]["id"] for n in node_list if n["data"]["kind"] == "group"]
    assert "in:NBA" in group_ids, "Focused group 'in:NBA' should be present"
    # Verify children are present
    child_ids = [n["data"]["id"] for n in node_list if n["data"]["kind"] == "child"]
    assert len(child_ids) > 0, "Expected at least one child in focus mode"


# Phase v0.0.2: edge labels and team production


def test_inflow_edge_labels():
    """Inflow edge labels are keyed by edge source (the group key)."""
    elems = build_elements(view, "Per $1M", ui_state)
    edges_by_source = {}
    for e in _edges(elems):
        if e["data"]["source"] != "team":
            edges_by_source[e["data"]["source"]] = e["data"]["label"]
    assert edges_by_source == {
        "in:Draft": "10,419",
        "in:NBA": "8,670",
        "in:Free Agency": "5,252",
        "in:Else": "",
    }, f"Got: {edges_by_source}"


def test_outflow_edge_labels_for_team():
    """Outflow edge labels (For team) keyed by edge target."""
    elems = build_elements(view, "Per $1M", ui_state)
    edges_by_target = {}
    for e in _edges(elems):
        if e["data"]["target"] != "team":
            edges_by_target[e["data"]["target"]] = e["data"]["label"]
    assert edges_by_target == {
        "out:Free Agency": "2,657",
        "out:NBA": "7,577",
        "out:Else": "53",
    }, f"Got: {edges_by_target}"


def test_outflow_edge_labels_for_next_team():
    """Outflow edge labels (For next team) keyed by edge target."""
    next_view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For next team")
    elems = build_elements(next_view, "Per $1M", ui_state)
    edges_by_target = {}
    for e in _edges(elems):
        if e["data"]["target"] != "team":
            edges_by_target[e["data"]["target"]] = e["data"]["label"]
    assert edges_by_target["out:NBA"] == "1,960", \
        f"Got: {edges_by_target['out:NBA']}"
    assert edges_by_target["out:Free Agency"] == "1,653", \
        f"Got: {edges_by_target['out:Free Agency']}"


def test_expanded_in_nba_child_edge_labels():
    """Expanded in:NBA child edges show production, keyed by source."""
    expanded_state = {"expanded": "in:NBA", "focus": None}
    elems = build_elements(view, "Per $1M", expanded_state)
    edges_by_source = {}
    for e in _edges(elems):
        src = e["data"]["source"]
        if src != "team" and src != "in:NBA" and not src.startswith("out:"):
            edges_by_source[src] = e["data"]["label"]
    assert edges_by_source.get("in:NBA:San Antonio Spurs") == "3,146", \
        f"Got: {edges_by_source.get('in:NBA:San Antonio Spurs')}"
    assert edges_by_source.get("in:NBA:Other (4)") == "248", \
        f"Got: {edges_by_source.get('in:NBA:Other (4)')}"


def test_team_label_production_in_both_modes():
    """Team label has production and per $1M in both modes, no % in pct mode."""
    for mode in ("Per $1M", "% of team"):
        elems = build_elements(view, mode, ui_state)
        team_node = next(n for n in _nodes(elems) if n["data"]["id"] == "team")
        label = team_node["data"]["label"]
        assert "24,340 production pts" in label, \
            f"Mode {mode!r}: expected '24,340 production pts' in label, got {label!r}"
        assert "42.1 per $1M" in label, \
            f"Mode {mode!r}: expected '42.1 per $1M' in label, got {label!r}"
        assert "%" not in label, \
            f"Mode {mode!r}: expected no '%' in team label, got {label!r}"