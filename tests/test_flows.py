"""Tests for flows.py -- golden numbers (SPEC §14).

Module-level tables loaded once. The node() helper searches groups and
children by their FlowView key (e.g. 'in:NBA:San Antonio Spurs').
"""

import pytest
from salaries_terminal.data import load_tables
from salaries_terminal.flows import compute_flow_view

tables = load_tables()


def node(view, side, key):
    """Find a group or child node in the FlowView by key.

    Children carry keys like 'in:NBA:San Antonio Spurs' (SPEC section 8);
    fall back to the label extracted from the key if a key is missing.
    """
    groups = view[side]
    child_label = key.split(":", 2)[-1] if key.count(":") >= 2 else None
    for g in groups:
        if g["key"] == key:
            return g
        if child_label:
            for c in g.get("children", []):
                if c.get("key") == key or c.get("label") == child_label:
                    return c
    return None


# ---- Default view: BOS, 2023-24->2025-26, sepfa=ON, outflow="For team" ----

def test_team():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    team = view["team"]
    assert team["per_1m"] == pytest.approx(42.061, abs=0.01)
    assert team["excluded_no_salary"] == 4


def test_in_draft():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:Draft")
    assert n["per_1m"] == pytest.approx(36.968, abs=0.01)
    assert n["pct"] == pytest.approx(42.804, abs=0.01)


def test_in_nba():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:NBA")
    assert n["per_1m"] == pytest.approx(33.497, abs=0.01)
    assert n["pct"] == pytest.approx(35.619, abs=0.01)


def test_in_free_agency():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:Free Agency")
    assert n["per_1m"] == pytest.approx(138.090, abs=0.01)
    assert n["pct"] == pytest.approx(21.577, abs=0.01)


def test_in_else():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:Else")
    assert n["per_1m"] is None
    assert n["pct"] is None


def test_in_nba_child_spurs():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:NBA:San Antonio Spurs")
    assert n["per_1m"] == pytest.approx(48.342, abs=0.01)
    assert n["pct"] == pytest.approx(12.925, abs=0.01)


def test_in_nba_full_children():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    in_nba = node(view, "inflow", "in:NBA")
    children = in_nba["children"]
    assert len(children) == 10
    # The last 4 (by production) should be Chicago Bulls, Philadelphia 76ers, Orlando Magic and Utah Jazz
    last4 = set(c["label"] for c in children[-4:])
    assert last4 == {"Chicago Bulls", "Philadelphia 76ers", "Orlando Magic", "Utah Jazz"}
    last4_prod = sum(c["production"] for c in children[-4:])
    assert last4_prod == pytest.approx(248.3, abs=0.5)
    # in:Free Agency has 14 children, out:NBA has 9, out:Free Agency has 7
    in_fa = node(view, "inflow", "in:Free Agency")
    assert len(in_fa["children"]) == 14
    out_nba = node(view, "outflow", "out:NBA")
    assert len(out_nba["children"]) == 9
    out_fa = node(view, "outflow", "out:Free Agency")
    assert len(out_fa["children"]) == 7


def test_in_draft_child_acc():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:Draft:ACC")
    assert n["per_1m"] == pytest.approx(26.782, abs=0.01)
    assert n["pct"] == pytest.approx(28.152, abs=0.01)


def test_in_draft_child_sec():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:Draft:SEC")
    assert n["per_1m"] == pytest.approx(619.385, abs=0.01)
    assert n["pct"] == pytest.approx(0.158, abs=0.01)


def test_out_nba():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "outflow", "out:NBA")
    assert n["per_1m"] == pytest.approx(25.380, abs=0.01)
    assert n["pct"] == pytest.approx(31.129, abs=0.01)


def test_out_free_agency():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "outflow", "out:Free Agency")
    assert n["per_1m"] == pytest.approx(70.079, abs=0.01)
    assert n["pct"] == pytest.approx(10.915, abs=0.01)


def test_out_else():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "outflow", "out:Else")
    assert n["per_1m"] == pytest.approx(44.134, abs=0.01)
    assert n["pct"] == pytest.approx(0.219, abs=0.01)


# ---- Separate FA = OFF ----

def test_sepfa_off_in_nba():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For team")
    n = node(view, "inflow", "in:NBA")
    assert n["per_1m"] == pytest.approx(43.551, abs=0.01)
    assert n["pct"] == pytest.approx(50.590, abs=0.01)


def test_sepfa_off_in_else():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For team")
    n = node(view, "inflow", "in:Else")
    assert n["per_1m"] == pytest.approx(113.911, abs=0.01)
    assert n["pct"] == pytest.approx(6.606, abs=0.01)


def test_sepfa_off_out_nba():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For team")
    n = node(view, "outflow", "out:NBA")
    assert n["per_1m"] == pytest.approx(30.417, abs=0.01)
    assert n["pct"] == pytest.approx(42.044, abs=0.01)


# ---- Outflow "For next team" ----

def test_next_team_sepfa_on_out_nba():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For next team")
    n = node(view, "outflow", "out:NBA")
    assert n["per_1m"] == pytest.approx(28.738, abs=0.01)


def test_next_team_sepfa_on_out_free_agency():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For next team")
    n = node(view, "outflow", "out:Free Agency")
    assert n["per_1m"] == pytest.approx(67.752, abs=0.01)


def test_next_team_sepfa_on_out_else():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For next team")
    n = node(view, "outflow", "out:Else")
    assert n["per_1m"] is None


def test_next_team_sepfa_off_out_nba():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For next team")
    n = node(view, "outflow", "out:NBA")
    assert n["per_1m"] == pytest.approx(39.019, abs=0.01)


# ---- Inflow % of team sums to 100 (±0.05) ----

def test_inflow_pct_sums_to_100_sepfa_on():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    total = sum(g["pct"] for g in view["inflow"] if g["pct"] is not None)
    assert total == pytest.approx(100.0, abs=0.05)


def test_inflow_pct_sums_to_100_sepfa_off():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For team")
    total = sum(g["pct"] for g in view["inflow"] if g["pct"] is not None)
    assert total == pytest.approx(100.0, abs=0.05)


def test_children_sorted():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    for side in ("inflow", "outflow"):
        for group in view[side]:
            children = group.get("children", [])
            salaried = [c for c in children if c["rows"] > 0]
            for i in range(1, len(salaried)):
                assert salaried[i - 1]["production"] >= salaried[i]["production"], \
                    f"{group['key']} children not sorted: {salaried[i-1]['label']} ({salaried[i-1]['production']}) < {salaried[i]['label']} ({salaried[i]['production']})"


def test_params_top_n():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    assert view["params"]["top_n"] == 6