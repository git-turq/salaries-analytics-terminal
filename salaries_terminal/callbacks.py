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
    )
    def update_view(team, season_start, season_end, separate_fa, outflow_basis):
        if season_start and season_end and season_start > season_end:
            return no_update, "season-error", "season-error"
        view = cached_flow_view(team, season_start, season_end, "on" in separate_fa, outflow_basis)
        return view, "", ""

    app.clientside_callback(
        ClientsideFunction(namespace="sat", function_name="render_map"),
        Output("flow-map-status", "children"),
        Input("flow-view", "data"),
        Input("names", "value"),
        State("branding", "data"),
    )

    @app.callback(
        Output("side-panel", "className"),
        Output("under-panel", "className"),
        Output("btn-guide", "className"),
        Output("btn-under", "className"),
        Input("btn-guide", "n_clicks"),
        Input("close-guide", "n_clicks"),
        Input("btn-under", "n_clicks"),
        Input("close-under", "n_clicks"),
        State("side-panel", "className"),
        State("under-panel", "className"),
    )
    def toggle_panels(bg, cg, bu, cu, side_cls, under_cls):
        tid = ctx.triggered_id
        side_open = "translate-x-full" not in side_cls.split()
        under_open = "translate-y-full" not in under_cls.split()

        if tid in ("btn-guide", "close-guide"):
            side_open = not side_open
        elif tid in ("btn-under", "close-under"):
            under_open = not under_open

        parts_side = side_cls.split()
        if side_open:
            parts_side = [p for p in parts_side if p != "translate-x-full"]
        else:
            if "translate-x-full" not in parts_side:
                parts_side.append("translate-x-full")
        new_side = " ".join(parts_side)

        parts_under = under_cls.split()
        if under_open:
            parts_under = [p for p in parts_under if p != "translate-y-full"]
        else:
            if "translate-y-full" not in parts_under:
                parts_under.append("translate-y-full")
        new_under = " ".join(parts_under)

        btn_guide_cls = "tool" + (" on" if side_open else "")
        btn_under_cls = "tool px-2" + (" on" if under_open else "")

        return new_side, new_under, btn_guide_cls, btn_under_cls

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