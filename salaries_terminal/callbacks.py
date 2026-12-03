"""All Dash callbacks (SPEC v0.0.3 §7)."""

from dash import (
    ClientsideFunction,
    Input,
    Output,
    State,
    ctx,
    no_update,
)

from salaries_terminal.branding import get_branding
from salaries_terminal.cache import cached_flow_view
from salaries_terminal.comparison import build_season_comparison
from salaries_terminal.data import load_tables


def register_callbacks(app):
    @app.callback(
        Output("flow-view", "data"),
        Output("season-start", "className"),
        Output("season-end", "className"),
        Input("team", "value"),
        Input("season-start", "value"),
        Input("season-end", "value"),
        Input("separate-fa", "value"),
        Input("outflow-basis", "value"),
        Input("metric", "value"),
    )
    def update_view(team, season_start, season_end, separate_fa, outflow_basis, metric):
        if season_start and season_end and season_start > season_end:
            return no_update, "season-error", "season-error"
        view = cached_flow_view(team, season_start, season_end, "on" in separate_fa, outflow_basis, metric)
        return view, "", ""

    app.clientside_callback(
        ClientsideFunction(namespace="sat", function_name="render_map"),
        Output("flow-map-status", "children"),
        Input("flow-view", "data"),
        Input("names", "value"),
        Input("per-1m", "value"),
        Input("map-area", "hidden"),
        State("branding", "data"),
    )

    @app.callback(
        Output("season-comparison", "hidden"),
        Output("map-area", "hidden"),
        Output("season-preview", "data-view"),
        Output("compare-seasons", "aria-expanded"),
        Output("compare-seasons", "children"),
        Input("compare-seasons", "n_clicks"),
    )
    def switch_view(clicks):
        if clicks and clicks % 2:
            return False, True, "comparison", "true", "Back to flow map"
        return True, False, "flow", "false", "Compare seasons"

    @app.callback(
        Output("season-comparison", "children"),
        Input("season-comparison", "hidden"),
        Input("flow-view", "data"),
    )
    def update_comparison(hidden, view):
        if hidden:
            return []
        if view is None:
            return "Loading season totals…"
        return build_season_comparison(load_tables(), view)

    @app.callback(
        Output("side-panel", "className"),
        Output("btn-guide", "className"),
        Input("btn-guide", "n_clicks"),
        Input("close-guide", "n_clicks"),
        State("side-panel", "className"),
    )
    def toggle_panels(bg, cg, side_cls):
        tid = ctx.triggered_id
        side_open = "translate-x-full" not in side_cls.split()

        if tid in ("btn-guide", "close-guide"):
            side_open = not side_open

        parts_side = side_cls.split()
        if side_open:
            parts_side = [p for p in parts_side if p != "translate-x-full"]
        else:
            if "translate-x-full" not in parts_side:
                parts_side.append("translate-x-full")
        new_side = " ".join(parts_side)

        btn_guide_cls = "tool" + (" on" if side_open else "")

        return new_side, btn_guide_cls

    @app.callback(
        Output("guide-body", "children"),
        Input("flow-view", "data"),
        Input("names", "value"),
    )
    def update_guide(view, names):
        if view is None:
            return []
        from salaries_terminal.guide import build_guide
        return build_guide(view, get_branding(), names)
