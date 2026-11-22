"""Inflow/outflow grouping and FlowView construction (SPEC sections 7-8)."""

import math

import numpy as np
import pandas as pd

from salaries_terminal.config import TOP_N_CHILDREN
from salaries_terminal.metrics import add_game_score, per_million, percent_of


def team_window_rows(tables, team_id, start, end):
    """Return the team's rows in the window, merged with stay/player/college,
    with game_score, production, conference_label, and team name mappings."""
    pts = tables["pts"].copy()
    pts = pts[
        (pts["team_id"] == team_id)
        & (pts["season"] >= start)
        & (pts["season"] <= end)
    ]
    pts = add_game_score(pts)

    stay = tables["stay"]
    team = tables["team"]
    player = tables["player"]
    college = tables["college"]

    team_node_map = dict(zip(team["node_id"], team["team_id"]))
    team_name_map = dict(zip(team["team_id"], team["team_fullname"]))

    rows = pts.merge(stay, on="stay_id", how="left", suffixes=("", "_stay"))
    rows = rows.merge(player, on="player_id", how="left", suffixes=("", "_player"))
    rows = rows.merge(college, on="college_id", how="left")

    rows["arrival_from_team"] = rows["arrival_from"].map(team_node_map)
    rows["departure_to_team"] = rows["departure_to"].map(team_node_map)
    rows["arrival_from_name"] = rows["arrival_from_team"].map(team_name_map)
    rows["departure_to_name"] = rows["departure_to_team"].map(team_name_map)

    def _conference_label(r):
        if pd.isna(r["college_id"]):
            return "No US college"
        if r["college_id"] == 0:
            return "High school"
        conf = r["college_conf"]
        if pd.isna(conf):
            return "Unknown conference"
        return conf

    rows["conference_label"] = rows.apply(_conference_label, axis=1)
    return rows


def inflow_group(row, separate_fa):
    """Inflow group for one row (SPEC section 7a)."""
    route = row["arrival_route"]
    if route == "draft":
        return "Draft"
    if route in ("trade", "waiver_claim"):
        return "NBA"
    if route == "free_agency":
        if separate_fa:
            return "Free Agency"
        if pd.notna(row["arrival_from"]):
            return "NBA"
        return "Else"
    return "Else"


def inflow_child(row, separate_fa):
    """Inflow child label for one row (SPEC section 7a)."""
    group = inflow_group(row, separate_fa)
    if group == "Draft":
        return row["conference_label"]
    route = row["arrival_route"]
    if group == "Free Agency":
        if pd.notna(row["arrival_from_name"]):
            return row["arrival_from_name"]
        return "No previous team"
    if group == "NBA":
        if pd.notna(row["arrival_from_name"]):
            return row["arrival_from_name"]
        return "No previous team"
    if group == "Else":
        if pd.isna(route):
            return "Comeback"
        if route == "expansion_draft":
            return "Expansion draft"
        if route == "other_league":
            return "Other league"
        if route == "free_agency":
            return "Undrafted free agent"
        return "Other"
    return "Other"


def departed_stays(tables, rows, start, end):
    """Return rows of stays that departed in the window (SPEC section 7b).

    A stay departed when departure_route is NOT NULL and the stay's last
    season over ALL regular-season pts rows is inside the window."""
    all_pts = tables["pts"]
    stay_last_season = all_pts.groupby("stay_id")["season"].max()

    mask = (
        rows["departure_route"].notna()
        & rows["stay_id"].map(stay_last_season).between(start, end)
    )
    return rows[mask].copy()


def outflow_group(row, separate_fa):
    """Outflow group for one departed row (SPEC section 7b)."""
    route = row["departure_route"]
    if route == "free_agency":
        return "Free Agency" if separate_fa else "NBA"
    if route == "trade":
        return "NBA"
    if route == "waived":
        return "NBA" if pd.notna(row["departure_to"]) else "Else"
    if route in ("retirement", "other_league"):
        return "Else"
    return "Else"


def outflow_child(row, separate_fa):
    """Outflow child label for one departed row (SPEC section 7b)."""
    group = outflow_group(row, separate_fa)
    route = row["departure_route"]
    if group == "Free Agency":
        if pd.notna(row["departure_to_name"]):
            return row["departure_to_name"]
        return "No next team"
    if group == "NBA":
        if pd.notna(row["departure_to_name"]):
            return row["departure_to_name"]
        return "No next team"
    if group == "Else":
        if route == "retirement":
            return "Retired"
        if route == "waived":
            return "Waived, unclaimed"
        if route == "other_league":
            return "Other league"
        return "Other"
    return "Other"


def next_team_rows(tables, departed, start, end):
    """For each departed stay, find the player's next stay at the
    departure_to team and return its rows in the window (SPEC section 7c).

    Each returned row carries the departed stay's outflow group/child labels
    and departure_route for split logic."""
    all_pts = tables["pts"]
    stay_last = all_pts.groupby("stay_id")["season"].max()
    stay_first = all_pts.groupby("stay_id")["season"].min()

    parts = []
    for stay_id, grp in departed.groupby("stay_id"):
        player_id = int(grp["player_id"].iloc[0])
        dep_to_team = grp["departure_to_team"].iloc[0]
        out_group = grp["_outflow_group"].iloc[0]
        out_child = grp["_outflow_child"].iloc[0]
        dep_route = grp["departure_route"].iloc[0]
        last_season = stay_last[stay_id]

        if pd.isna(dep_to_team):
            continue

        candidate_ids = all_pts[
            (all_pts["player_id"] == player_id)
            & (all_pts["team_id"] == dep_to_team)
        ]["stay_id"].unique()

        best = None
        best_first = None
        for sid in candidate_ids:
            if sid == stay_id:
                continue
            first = stay_first[sid]
            if first >= last_season:
                if best is None or first < best_first:
                    best = sid
                    best_first = first

        if best is None:
            continue

        nrows = all_pts[
            (all_pts["stay_id"] == best)
            & (all_pts["season"] >= start)
            & (all_pts["season"] <= end)
        ].copy()
        nrows["_outflow_group"] = out_group
        nrows["_outflow_child"] = out_child
        nrows["departure_route"] = dep_route
        parts.append(nrows)

    if parts:
        return pd.concat(parts, ignore_index=True)
    return pd.DataFrame()


def _clean(val):
    if isinstance(val, (np.integer,)):
        return int(val)
    if isinstance(val, (np.floating,)):
        return None if math.isnan(val) else float(val)
    if isinstance(val, float) and math.isnan(val):
        return None
    return val


def summarize(rows, team_production=None):
    """Compute production/salary/per_1m/pct/players/rows for salaried rows."""
    sal = rows[rows["has_salary"]]
    if len(sal) == 0:
        return {
            "production": 0,
            "salary": 0,
            "per_1m": None,
            "pct": None,
            "players": 0,
            "rows": 0,
        }
    prod = float(sal["production"].sum())
    salary = float(sal["cash_salary"].sum())
    players = int(sal["player_id"].nunique())
    nrows = int(len(sal))
    return {
        "production": prod,
        "salary": salary,
        "per_1m": per_million(prod, salary),
        "pct": percent_of(prod, team_production),
        "players": players,
        "rows": nrows,
    }


def _sub_summary(rows, team_production):
    if len(rows) == 0:
        return {"production": 0, "salary": 0, "per_1m": None, "pct": None}
    prod = float(rows["production"].sum())
    salary = float(rows["cash_salary"].sum())
    return {
        "production": prod,
        "salary": salary,
        "per_1m": per_million(prod, salary),
        "pct": percent_of(prod, team_production),
    }


def build_children(rows, child_col, team_production, split_col=None, key_prefix=None):
    """Group rows by child_col, sort by production, take top N + Other.

    When split_col is given (separate FA off, NBA group), add direct/agents
    sub-summaries. split_col is 'arrival_route' or 'departure_route'.
    key_prefix (e.g. 'in:NBA') gives each child its stable FlowView key
    'in:<Group>:<child label>' (SPEC section 8)."""
    children = []
    for label, grp in rows.groupby(child_col):
        child = summarize(grp, team_production)
        child["label"] = label
        if key_prefix is not None:
            child["key"] = f"{key_prefix}:{label}"
        child["direct"] = None
        child["agents"] = None
        if split_col is not None:
            if split_col == "arrival_route":
                direct_mask = grp["arrival_route"].isin(("trade", "waiver_claim"))
                agent_mask = grp["arrival_route"] == "free_agency"
            else:
                direct_mask = grp["departure_route"].isin(("trade", "waived"))
                agent_mask = grp["departure_route"] == "free_agency"
            child["direct"] = _sub_summary(grp[direct_mask], team_production)
            child["agents"] = _sub_summary(grp[agent_mask], team_production)
        children.append(child)

    # Sort by production, largest first; children with no salaried rows sort
    # last (SPEC section 7d).
    children.sort(key=lambda c: (c["rows"] == 0, -c["production"]))

    if len(children) > TOP_N_CHILDREN:
        top = children[:TOP_N_CHILDREN]
        rest = children[TOP_N_CHILDREN:]
        merged_prod = sum(c["production"] for c in rest)
        merged_sal = sum(c["salary"] for c in rest)
        merged_players = sum(c["players"] for c in rest)
        merged_rows = sum(c["rows"] for c in rest)
        k = len(rest)
        merged = {
            "label": f"Other ({k})",
            "key": f"{key_prefix}:Other ({k})" if key_prefix is not None else None,
            "production": merged_prod,
            "salary": merged_sal,
            "per_1m": per_million(merged_prod, merged_sal),
            "pct": percent_of(merged_prod, team_production),
            "players": merged_players,
            "rows": merged_rows,
            "direct": None,
            "agents": None,
        }
        if split_col is not None:
            all_rest = pd.concat(
                [grp for label, grp in rows.groupby(child_col)
                 for c in rest if c["label"] == label],
                ignore_index=True,
            ) if rest else pd.DataFrame()
            if not all_rest.empty:
                if split_col == "arrival_route":
                    d_mask = all_rest["arrival_route"].isin(("trade", "waiver_claim"))
                    a_mask = all_rest["arrival_route"] == "free_agency"
                else:
                    d_mask = all_rest["departure_route"].isin(("trade", "waived"))
                    a_mask = all_rest["departure_route"] == "free_agency"
                merged["direct"] = _sub_summary(all_rest[d_mask], team_production) if d_mask.any() else {"production": 0, "salary": 0, "per_1m": None, "pct": None}
                merged["agents"] = _sub_summary(all_rest[a_mask], team_production) if a_mask.any() else {"production": 0, "salary": 0, "per_1m": None, "pct": None}
        top.append(merged)
        children = top

    for c in children:
        for k in ("production", "salary"):
            c[k] = _clean(c[k])

    return children


def compute_flow_view(tables, team_id, start, end, separate_fa, outflow_basis):
    """Assemble the full FlowView dict (SPEC section 8).

    Returns plain JSON-serializable types only. NaN becomes None."""
    rows = team_window_rows(tables, team_id, start, end)

    excluded_no_salary = int((~rows["has_salary"]).sum())
    team_summary = summarize(rows)
    team_production = team_summary["production"]
    team_summary["pct"] = None
    team_name = tables["team"].set_index("team_id").loc[team_id, "team_fullname"]

    # --- Inflow ---
    rows["_inflow_group"] = rows.apply(
        lambda r: inflow_group(r, separate_fa), axis=1
    )
    rows["_inflow_child"] = rows.apply(
        lambda r: inflow_child(r, separate_fa), axis=1
    )

    inflow_labels = ["Draft", "NBA", "Free Agency", "Else"] if separate_fa else ["Draft", "NBA", "Else"]
    inflow_groups = []
    for glabel in inflow_labels:
        grp_rows = rows[rows["_inflow_group"] == glabel]
        grp_sum = summarize(grp_rows, team_production)
        split = "arrival_route" if (glabel == "NBA" and not separate_fa) else None
        children = build_children(grp_rows, "_inflow_child", team_production,
                                  split_col=split, key_prefix=f"in:{glabel}")
        grp_sum = {k: _clean(v) if isinstance(v, (float, np.floating, np.integer)) else v for k, v in grp_sum.items()}
        inflow_groups.append({
            "key": f"in:{glabel}",
            "label": glabel,
            **grp_sum,
            "children": children,
        })

    # --- Outflow ---
    departed = departed_stays(tables, rows, start, end)
    if len(departed) > 0:
        departed = departed.copy()
        departed["_outflow_group"] = departed.apply(
            lambda r: outflow_group(r, separate_fa), axis=1
        )
        departed["_outflow_child"] = departed.apply(
            lambda r: outflow_child(r, separate_fa), axis=1
        )

    if outflow_basis == "For next team" and len(departed) > 0:
        outflow_src = next_team_rows(tables, departed, start, end)
        if len(outflow_src) > 0:
            outflow_src = add_game_score(outflow_src)
    else:
        outflow_src = departed

    if len(outflow_src) == 0:
        # No departed stays: the outflow groups must still exist, empty
        # (SPEC section 7e). Give the empty frame the columns that
        # summarize/build_children expect.
        outflow_src = pd.DataFrame(
            columns=["player_id", "cash_salary", "production",
                     "has_salary", "_outflow_group", "_outflow_child"]
        )

    outflow_labels = ["Free Agency", "NBA", "Else"] if separate_fa else ["NBA", "Else"]
    outflow_groups = []
    for glabel in outflow_labels:
        if len(outflow_src) > 0:
            grp_rows = outflow_src[outflow_src["_outflow_group"] == glabel]
        else:
            grp_rows = outflow_src
        grp_sum = summarize(grp_rows, team_production)
        split = "departure_route" if (glabel == "NBA" and not separate_fa) else None
        children = build_children(grp_rows, "_outflow_child", team_production,
                                  split_col=split, key_prefix=f"out:{glabel}")
        grp_sum = {k: _clean(v) if isinstance(v, (float, np.floating, np.integer)) else v for k, v in grp_sum.items()}
        outflow_groups.append({
            "key": f"out:{glabel}",
            "label": glabel,
            **grp_sum,
            "children": children,
        })

    view = {
        "team": {
            "team_id": team_id,
            "name": team_name,
            **team_summary,
            "excluded_no_salary": excluded_no_salary,
        },
        "params": {
            "start": start,
            "end": end,
            "separate_fa": separate_fa,
            "outflow_basis": outflow_basis,
        },
        "inflow": inflow_groups,
        "outflow": outflow_groups,
    }

    return view