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
    assert n["pct"] == pytest.approx(42.613, abs=0.01)


def test_in_nba():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:NBA")
    assert n["per_1m"] == pytest.approx(33.497, abs=0.01)
    assert n["pct"] == pytest.approx(35.459, abs=0.01)


def test_in_free_agency():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:Free Agency")
    assert n["per_1m"] == pytest.approx(152.359, abs=0.01)
    assert n["pct"] == pytest.approx(15.352, abs=0.01)


def test_in_else():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:Else")
    assert n["per_1m"] == pytest.approx(113.911, abs=0.01)
    assert n["pct"] == pytest.approx(6.576, abs=0.01)


def test_in_nba_child_spurs():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:NBA:San Antonio Spurs")
    assert n["per_1m"] == pytest.approx(48.342, abs=0.01)
    assert n["pct"] == pytest.approx(12.867, abs=0.01)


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
    assert len(in_fa["children"]) == 13
    out_nba = node(view, "outflow", "out:NBA")
    assert len(out_nba["children"]) == 9
    out_fa = node(view, "outflow", "out:Free Agency")
    assert len(out_fa["children"]) == 7


def test_in_draft_child_acc():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:Draft:ACC")
    assert n["per_1m"] == pytest.approx(26.782, abs=0.01)
    assert n["pct"] == pytest.approx(28.026, abs=0.01)


def test_in_draft_child_sec():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:Draft:SEC")
    assert n["per_1m"] == pytest.approx(619.385, abs=0.01)
    assert n["pct"] == pytest.approx(0.158, abs=0.01)


def test_out_nba():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "outflow", "out:NBA")
    assert n["per_1m"] == pytest.approx(25.380, abs=0.01)
    assert n["pct"] == pytest.approx(31.161, abs=0.01)


def test_out_free_agency():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "outflow", "out:Free Agency")
    assert n["per_1m"] == pytest.approx(70.079, abs=0.01)
    assert n["pct"] == pytest.approx(11.113, abs=0.01)


def test_out_else():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "outflow", "out:Else")
    assert n["per_1m"] == pytest.approx(44.134, abs=0.01)
    assert n["pct"] == pytest.approx(0.247, abs=0.01)


# ---- Separate FA = OFF ----

def test_sepfa_off_in_nba():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For team")
    n = node(view, "inflow", "in:NBA")
    assert n["per_1m"] == pytest.approx(43.551, abs=0.01)
    assert n["pct"] == pytest.approx(50.811, abs=0.01)


def test_sepfa_off_in_else():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For team")
    n = node(view, "inflow", "in:Else")
    assert n["per_1m"] == pytest.approx(113.911, abs=0.01)
    assert n["pct"] == pytest.approx(6.576, abs=0.01)


def test_sepfa_off_out_nba():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For team")
    n = node(view, "outflow", "out:NBA")
    assert n["per_1m"] == pytest.approx(30.417, abs=0.01)
    assert n["pct"] == pytest.approx(42.274, abs=0.01)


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


def test_invariants_default_view():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    team = view["team"]
    assert team["production"] == pytest.approx(24449.6, abs=0.5)
    in_draft = node(view, "inflow", "in:Draft")
    assert in_draft["production"] == pytest.approx(10418.7, abs=0.5)
    in_nba = node(view, "inflow", "in:NBA")
    assert in_nba["production"] == pytest.approx(8669.6, abs=0.5)
    in_fa = node(view, "inflow", "in:Free Agency")
    in_else = node(view, "inflow", "in:Else")
    assert in_fa["production"] + in_else["production"] == pytest.approx(5361.3, abs=0.5)
    out_fa = node(view, "outflow", "out:Free Agency")
    out_nba = node(view, "outflow", "out:NBA")
    out_else = node(view, "outflow", "out:Else")
    assert out_fa["production"] + out_nba["production"] + out_else["production"] == pytest.approx(10396.3, abs=0.5)


def test_draft_child_is_league():
    view = compute_flow_view(tables, "MIL", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:Draft:National Basketball League (Australia, incl. NZ clubs)")
    assert n is not None
    assert n["production"] > 0


def test_other_is_not_empty():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    n = node(view, "inflow", "in:Else")
    assert n["production"] > 0


def test_no_salary_rows_counted():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    fa = node(view, "inflow", "in:Free Agency")
    memphis = [c for c in fa["children"] if c["label"] == "Memphis Grizzlies"]
    assert len(memphis) == 1
    assert memphis[0]["production"] == pytest.approx(7.2, abs=0.2)
    assert memphis[0]["per_1m"] is None


@pytest.mark.parametrize("metric,column", [
    ("points", "avg_pts"),
    ("rebounds", "tot_rb"),
    ("assists", "asts"),
    ("steals", "stls"),
    ("blocks", "blks"),
    ("threes", "thr_pt"),
    ("minutes", "minutes_played"),
])
def test_metric_totals(metric, column):
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team", metric=metric)
    pts = tables["pts"]
    bos_pts = pts[(pts["team_id"] == "BOS") & (pts["season"] >= "2023-24") & (pts["season"] <= "2025-26")]
    stat_totals = bos_pts[column] * bos_pts["games"]
    expected = float(stat_totals.sum())
    assert view["team"]["production"] == pytest.approx(expected, abs=0.5)
    top_three = stat_totals.groupby(bos_pts["player_id"]).sum().nlargest(3)
    player_names = tables["player"].set_index("player_id")["player_name"]
    leaders = view["team"]["top_players"]
    assert [player["name"] for player in leaders] == top_three.index.map(player_names).tolist()
    assert [player["production"] for player in leaders] == pytest.approx(top_three.tolist())
    assert view["team"]["top_three_share_pct"] == pytest.approx(100 * top_three.sum() / expected)


@pytest.mark.parametrize("team,start,metric,expected", [
    ("BOS", "2023-24", "production", 40.89318617),
    ("GSW", "2023-24", "steals", 28.81880895),
    ("GSW", "2025-26", "steals", 31.34272535),
])
def test_top_three_share_by_team_and_window(team, start, metric, expected):
    view = compute_flow_view(tables, team, start, "2025-26", True, "For next team", metric=metric)
    assert view["team"]["top_three_share_pct"] == pytest.approx(expected)


def test_params_metric():
    view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
    assert view["params"]["metric"] == "production"
    assert view["params"]["unit"] == "pts"
    assert view["params"]["unit_long"] == "production pts"
    assert view["params"]["salary_floor"] == 500000
