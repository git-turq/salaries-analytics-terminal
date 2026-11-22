"""All Dash callbacks (SPEC v0.0.1 section 12)."""

from dash import Input, Output, State, ctx, no_update

from salaries_terminal.data import load_tables
from salaries_terminal.flows import compute_flow_view
from salaries_terminal.elements import build_elements


def _next_ui_state(trigger, tap_kind, tap_id, current):
    """Pure decision logic for update_ui_state (SPEC §12).

    Returns the new ui_state dict or dash.no_update.
    tap_kind and tap_id come from tapNode["data"]["kind"] and ["id"],
    already processed (magnifier id stripped to group key).
    """
    control_ids = {
        "team-select", "metric-select", "season-start",
        "season-end", "separate-fa", "outflow-basis",
    }

    if trigger in control_ids:
        return {"expanded": None, "focus": None}

    if trigger == "back-button":
        exp = current.get("expanded") if current else None
        return {"expanded": exp, "focus": None}

    if trigger == "flow-map":
        if tap_kind is None:
            return no_update

        current_expanded = current.get("expanded") if current else None

        if tap_kind == "group":
            if tap_id == current_expanded:
                return {"expanded": None, "focus": None}
            return {"expanded": tap_id, "focus": None}

        if tap_kind == "magnifier":
            if current_expanded:
                return {"expanded": current_expanded, "focus": current_expanded}
            return {"expanded": None, "focus": None}

        if tap_kind == "ghost":
            return {"expanded": current_expanded, "focus": None}

        if tap_kind in ("team", "child"):
            return no_update

    return no_update


def register_callbacks(app):
    @app.callback(
        Output("flow-view", "data"),
        Output("excluded-note", "children"),
        Output("season-start", "error"),
        Output("season-end", "error"),
        Input("team-select", "value"),
        Input("metric-select", "value"),
        Input("season-start", "value"),
        Input("season-end", "value"),
        Input("separate-fa", "checked"),
        Input("outflow-basis", "value"),
        prevent_initial_call=False,
    )
    def update_view(team_id, metric, season_start, season_end, separate_fa, outflow_basis):
        invalid = season_start and season_end and season_start > season_end
        if invalid:
            return (
                no_update,
                no_update,
                "Start must be on or before end",
                "Start must be on or before end",
            )

        tables = load_tables()
        view = compute_flow_view(tables, team_id, season_start, season_end, separate_fa, outflow_basis)
        n = view["team"]["excluded_no_salary"]
        note = f"{n} player-seasons left out (no salary)" if n else ""
        return view, note, None, None

    @app.callback(
        Output("flow-map", "elements"),
        Output("flow-map", "layout"),
        Output("back-button", "style"),
        Input("flow-view", "data"),
        Input("mode-control", "value"),
        Input("ui-state", "data"),
        prevent_initial_call=False,
    )
    def render_map(view, mode, ui_state):
        if view is None:
            return [], {"name": "preset", "fit": True, "padding": 30}, {"display": "none"}

        elements = build_elements(view, mode, ui_state)
        layout = {"name": "preset", "fit": True, "padding": 30}
        back_style = {"display": "block"} if ui_state and ui_state.get("focus") else {"display": "none"}
        return elements, layout, back_style

    @app.callback(
        Output("ui-state", "data"),
        Input("flow-map", "tapNode"),
        Input("back-button", "n_clicks"),
        Input("team-select", "value"),
        Input("metric-select", "value"),
        Input("season-start", "value"),
        Input("season-end", "value"),
        Input("separate-fa", "checked"),
        Input("outflow-basis", "value"),
        State("ui-state", "data"),
        prevent_initial_call=False,
    )
    def update_ui_state(tap_node, n_clicks, team_id, metric, season_start, season_end, separate_fa, outflow_basis, current_state):
        triggered = ctx.triggered_id
        current = current_state or {"expanded": None, "focus": None}

        if triggered == "flow-map" and tap_node is not None:
            data = tap_node.get("data", {}) if isinstance(tap_node, dict) else {}
            tap_kind = data.get("kind")
            tap_id = data.get("id")
            if tap_kind == "magnifier" and tap_id:
                tap_id = tap_id[4:]
        else:
            tap_kind = None
            tap_id = None

        return _next_ui_state(triggered, tap_kind, tap_id, current)

    # Retractable side/under panels (Chief's design request, 2026-11-21):
    # both start retracted so the flow map fills the screen; the title-row
    # buttons bring back the (empty) panels. The left column is flex:1, so
    # hiding the side panel gives its 30% to the map.
    @app.callback(
        Output("side-panel", "style"),
        Output("under-panel", "style"),
        Output("panel-state", "data"),
        Input("toggle-side", "n_clicks"),
        Input("toggle-under", "n_clicks"),
        State("panel-state", "data"),
        prevent_initial_call=False,
    )
    def toggle_panels(side_clicks, under_clicks, state):
        state = state or {"side": False, "under": False}
        triggered = ctx.triggered_id
        if triggered == "toggle-side" and side_clicks:
            state = {**state, "side": not state["side"]}
        elif triggered == "toggle-under" and under_clicks:
            state = {**state, "under": not state["under"]}
        side_style = (
            {"width": "30%", "minHeight": 0, "flexShrink": 0}
            if state["side"] else {"display": "none"}
        )
        under_style = (
            {"flex": "3", "minHeight": 0}
            if state["under"] else {"display": "none"}
        )
        return side_style, under_style, state