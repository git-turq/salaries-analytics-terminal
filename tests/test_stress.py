"""Stress tests for the FlowView API (v0.0.4b). Sweeps every team, metric,
edge season, and relocated franchise; also tests the HTTP layer and cache."""

import json
import time

import pytest

from salaries_terminal.cache import cached_flow_view
from salaries_terminal.config import METRICS
from salaries_terminal.data import load_tables
from salaries_terminal.flows import compute_flow_view

tables = load_tables()
ALL_TEAMS = sorted(tables["team"]["team_id"].tolist())
ALL_METRICS = list(METRICS.keys())
SEASONS = tables["season"]["season"].tolist()
FIRST_SEASON = SEASONS[0]
LAST_SEASON = SEASONS[-1]
DEFAULT_START = "2023-24"
DEFAULT_END = "2025-26"
RELOCATED = ["BRK", "CHO", "NOP", "OKC", "MEM"]


# ---------------------------------------------------------------------------
# A. Invariant checker
# ---------------------------------------------------------------------------

def _collect_keys(view):
    """Return a flat set of every 'key' in the view (groups + children)."""
    keys = set()
    for side in ("inflow", "outflow"):
        for group in view[side]:
            keys.add(group["key"])
            for child in group.get("children", []):
                if child.get("key") is not None:
                    keys.add(child["key"])
    return keys


def _check_nan_inf(obj, path=""):
    """Recursively check for NaN/inf in a JSON-serialisable structure."""
    if isinstance(obj, float):
        if obj != obj or obj == float("inf") or obj == float("-inf"):
            raise AssertionError(f"NaN or Inf at {path}: {obj}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _check_nan_inf(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _check_nan_inf(v, f"{path}[{i}]")


def _check_no_nan_inf(view):
    json.dumps(view, allow_nan=False)
    _check_nan_inf(view)


def _check_inflow_sums(view, tol):
    team_prod = view["team"]["production"]
    inflow_sum = sum(g["production"] for g in view["inflow"])
    if abs(team_prod) > 0 or abs(inflow_sum) > 0:
        assert abs(inflow_sum - team_prod) <= tol * max(1, abs(team_prod)), (
            f"inflow sum {inflow_sum} != team production {team_prod}"
        )
    pct_sum = sum(g["pct"] for g in view["inflow"] if g["pct"] is not None)
    if team_prod > 0:
        assert abs(pct_sum - 100) <= 0.05, f"inflow pct sum {pct_sum} != 100"


def _check_children_add_up(group, tol):
    children = group.get("children", [])
    if not children:
        return
    child_sum = sum(c["production"] for c in children)
    parent_prod = group["production"]
    if abs(parent_prod) > 0 or abs(child_sum) > 0:
        assert abs(child_sum - parent_prod) <= tol * max(1, abs(parent_prod)), (
            f"children production {child_sum} != parent {parent_prod} for {group.get('key', group.get('label', '?'))}"
        )


def _check_children_add_up_recursive(groups, tol):
    for group in groups:
        _check_children_add_up(group, tol)
        for child in group.get("children", []):
            _check_children_add_up(child, tol)


def _check_per_1m(view):
    """Check per_1m is None when salary is 0; otherwise finite; salary >= 0."""
    team = view["team"]
    if team["salary"] == 0:
        assert team["per_1m"] is None, f"team per_1m should be None when salary=0"
    elif team["per_1m"] is not None:
        assert team["per_1m"] == team["per_1m"], f"team per_1m is NaN"
    assert team["salary"] >= 0, f"team salary < 0"

    for side in ("inflow", "outflow"):
        for group in view[side]:
            if group["salary"] == 0:
                assert group["per_1m"] is None, f"{group['key']} per_1m should be None when salary=0"
            elif group["per_1m"] is not None:
                assert group["per_1m"] == group["per_1m"], f"{group['key']} per_1m is NaN"
            assert group["salary"] >= 0, f"{group['key']} salary < 0"
            for child in group.get("children", []):
                if child["salary"] == 0:
                    assert child["per_1m"] is None, f"{child.get('key', child.get('label', '?'))} per_1m should be None when salary=0"
                elif child["per_1m"] is not None:
                    assert child["per_1m"] == child["per_1m"], f"{child.get('key', child.get('label', '?'))} per_1m is NaN"
                assert child["salary"] >= 0, f"{child.get('key', child.get('label', '?'))} salary < 0"


def _check_top_three(view):
    team = view["team"]
    top = team.get("top_players", [])
    assert len(top) <= 3, f"top_players has {len(top)} entries"
    for i, p in enumerate(top):
        assert isinstance(p["name"], str) and len(p["name"]) > 0, f"top_players[{i}] name invalid: {p['name']!r}"
    for i in range(1, len(top)):
        assert top[i - 1]["production"] >= top[i]["production"], (
            f"top_players not sorted descending: {top[i-1]['production']} < {top[i]['production']}"
        )
    metric = view["params"]["metric"]
    if team["production"] > 0 and metric != "production":
        pct = team["top_three_share_pct"]
        assert pct is not None, "top_three_share_pct should not be None when team production > 0 and metric != 'production'"
        assert 0 <= pct <= 100, f"top_three_share_pct {pct} outside [0, 100]"


def _check_outflow_sane(view, tol):
    outflow_basis = view["params"]["outflow_basis"]
    metric = view["params"]["metric"]
    team_prod = view["team"]["production"]
    if outflow_basis == "For team" and metric != "production" and team_prod > 0:
        outflow_sum = sum(g["production"] for g in view["outflow"])
        assert outflow_sum <= team_prod + tol * max(1, team_prod), (
            f"outflow sum {outflow_sum} > team production {team_prod}"
        )


def _check_keys_unique(view):
    keys = _collect_keys(view)
    total = 0
    for side in ("inflow", "outflow"):
        total += len(view[side])
        for g in view[side]:
            total += len(g.get("children", []))
    assert len(keys) == total, f"duplicate keys found: {total} items but {len(keys)} unique keys"


def _check_params(view, start, end, metric, outflow_basis, separate_fa):
    params = view["params"]
    assert params["start"] == start, f"params start {params['start']} != {start}"
    assert params["end"] == end, f"params end {params['end']} != {end}"
    assert params["metric"] == metric, f"params metric {params['metric']} != {metric}"
    assert params["outflow_basis"] == outflow_basis, f"params outflow_basis {params['outflow_basis']} != {outflow_basis}"
    assert params["separate_fa"] == separate_fa, f"params separate_fa {params['separate_fa']} != {separate_fa}"


def check_view(view, start=None, end=None, metric=None, outflow_basis=None, separate_fa=None):
    """Run all invariant checks on a FlowView."""
    tol = 1e-6
    _check_no_nan_inf(view)
    _check_inflow_sums(view, tol)
    _check_children_add_up_recursive(view["inflow"], tol)
    _check_children_add_up_recursive(view["outflow"], tol)
    _check_per_1m(view)
    _check_top_three(view)
    _check_outflow_sane(view, tol)
    _check_keys_unique(view)
    if start is not None:
        _check_params(view, start, end, metric, outflow_basis, separate_fa)


# ---------------------------------------------------------------------------
# B. Parametrized sweeps
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("team_id", ALL_TEAMS)
@pytest.mark.parametrize("outflow_basis", ["For team", "For next team"])
def test_sweep_all_teams_both_bases(team_id, outflow_basis):
    view = compute_flow_view(tables, team_id, DEFAULT_START, DEFAULT_END, True, outflow_basis)
    check_view(view, DEFAULT_START, DEFAULT_END, "production", outflow_basis, True)


@pytest.mark.parametrize("metric", ALL_METRICS)
@pytest.mark.parametrize("separate_fa", [True, False])
@pytest.mark.parametrize("outflow_basis", ["For team", "For next team"])
def test_sweep_all_metrics_bos(metric, separate_fa, outflow_basis):
    view = compute_flow_view(tables, "BOS", DEFAULT_START, DEFAULT_END, separate_fa, outflow_basis, metric=metric)
    check_view(view, DEFAULT_START, DEFAULT_END, metric, outflow_basis, separate_fa)


@pytest.mark.parametrize("team_id", ALL_TEAMS)
@pytest.mark.parametrize("season", [FIRST_SEASON, LAST_SEASON])
def test_sweep_edge_seasons(team_id, season):
    view = compute_flow_view(tables, team_id, season, season, True, "For team")
    check_view(view, season, season, "production", "For team", True)


@pytest.mark.parametrize("team_id", RELOCATED)
def test_sweep_relocated(team_id):
    view = compute_flow_view(tables, team_id, FIRST_SEASON, LAST_SEASON, True, "For next team")
    check_view(view, FIRST_SEASON, LAST_SEASON, "production", "For next team", True)


# ---------------------------------------------------------------------------
# C. HTTP layer (Flask test client)
# ---------------------------------------------------------------------------

from app import app

DASH_OUTPUT = "..flow-view.data...season-start.className...season-end.className.."

client = app.server.test_client()


def _post_update(team, season_start, season_end, separate_fa, outflow_basis, metric):
    payload = {
        "output": DASH_OUTPUT,
        "outputs": [
            {"id": "flow-view", "property": "data"},
            {"id": "season-start", "property": "className"},
            {"id": "season-end", "property": "className"},
        ],
        "inputs": [
            {"id": "team", "property": "value", "value": team},
            {"id": "season-start", "property": "value", "value": season_start},
            {"id": "season-end", "property": "value", "value": season_end},
            {"id": "separate-fa", "property": "value", "value": separate_fa},
            {"id": "outflow-basis", "property": "value", "value": outflow_basis},
            {"id": "metric", "property": "value", "value": metric},
        ],
        "changedPropIds": ["team.value"],
        "state": [],
    }
    return client.post("/_dash-update-component", json=payload)


def test_http_get_root():
    r = client.get("/")
    assert r.status_code == 200


def test_http_get_layout():
    r = client.get("/_dash-layout")
    assert r.status_code == 200


def test_http_get_dependencies():
    r = client.get("/_dash-dependencies")
    assert r.status_code == 200


def test_http_post_normal():
    r = _post_update("BOS", "2023-24", "2025-26", ["on"], "For team", "production")
    assert r.status_code == 200
    data = r.get_json()
    view = data["response"]["flow-view"]["data"]
    check_view(view, "2023-24", "2025-26", "production", "For team", True)


def test_http_post_reversed_seasons():
    r = _post_update("BOS", "2025-26", "2023-24", ["on"], "For team", "production")
    assert r.status_code in (200, 204)
    if r.status_code == 200:
        data = r.get_json()
        resp = data.get("response", {})
        assert resp.get("season-start", {}).get("className") == "season-error"
        assert resp.get("season-end", {}).get("className") == "season-error"


@pytest.mark.xfail(reason="BUG: callback crashes with KeyError: None when team=None; fix: guard cached_flow_view call in callbacks.py line 31")
def test_http_post_team_none():
    r = _post_update(None, "2023-24", "2025-26", ["on"], "For team", "production")
    assert r.status_code != 500, "team=None should not crash"


def test_http_post_separate_fa_empty():
    r = _post_update("BOS", "2023-24", "2025-26", [], "For team", "production")
    assert r.status_code == 200
    data = r.get_json()
    view = data["response"]["flow-view"]["data"]
    check_view(view, "2023-24", "2025-26", "production", "For team", False)


# ---------------------------------------------------------------------------
# D. Speed and cache
# ---------------------------------------------------------------------------

def test_speed_full_range_lal():
    t0 = time.perf_counter()
    view = compute_flow_view(tables, "LAL", FIRST_SEASON, LAST_SEASON, True, "For next team")
    elapsed = time.perf_counter() - t0
    check_view(view, FIRST_SEASON, LAST_SEASON, "production", "For next team", True)
    assert elapsed < 10, f"compute_flow_view full range took {elapsed:.2f}s"


def test_cache_hit_speed():
    cached_flow_view.cache_clear()
    args = ("LAL", FIRST_SEASON, LAST_SEASON, True, "For next team", "production")
    cached_flow_view(*args)
    t0 = time.perf_counter()
    cached_flow_view(*args)
    elapsed = time.perf_counter() - t0
    assert elapsed < 0.05, f"cached_flow_view second call took {elapsed:.4f}s"