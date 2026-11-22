"""FlowView to Cytoscape elements (SPEC section 10).

Phase 2: base map only (team + groups + group edges).
Phase 3: expands to handle children, magnifier, ghost, focus mode.
"""


def _stack(n, gap):
    """Centered stack positions: y_i = (i - (n - 1) / 2) * gap."""
    if n == 0:
        return []
    center = (n - 1) / 2
    return [(i - center) * gap for i in range(n)]


def _fmt_value(node, mode):
    """Format a node's display value as a string."""
    val = node.get("per_1m" if mode == "Per $1M" else "pct")
    if val is None:
        return chr(0x2014)
    if mode == "Per $1M":
        return f"{val:,.1f} per $1M"
    return f"{val:,.1f}%"


def _fmt_da_sub(sub, mode):
    """Format a single part of a Direct/Agents sub-dict."""
    if sub is None:
        return chr(0x2014)
    val = sub.get("per_1m" if mode == "Per $1M" else "pct")
    if val is None:
        return chr(0x2014)
    if mode == "Per $1M":
        return f"{val:,.1f}"
    return f"{val:,.1f}%"


def _fmt_production(v):
    """Whole production points with thousands separators; '' when there is no value."""
    return "" if v is None or v == 0 else f"{v:,.0f}"


def _child_label(child, mode):
    """Build the label for a child node, with optional Direct/Agents line."""
    label = child["label"]
    val_line = _fmt_value(child, mode)
    if child.get("direct") is None:
        return f"{label}\n{val_line}"
    d = _fmt_da_sub(child["direct"], mode)
    a = _fmt_da_sub(child["agents"], mode)
    return f"{label}\n{val_line}\nDirect {d} \u00b7 Agents {a}"


def _node(id_, label, kind, side, group, x, y, classes):
    """Build a Cytoscape node element dict."""
    return {
        "data": {
            "id": id_,
            "label": label,
            "kind": kind,
            "side": side,
            "group": group,
            "hx": x,
            "hy": y,
        },
        "position": {"x": x, "y": y},
        "classes": classes,
    }


def _edge(source, target, width, classes="", label=""):
    """Build a Cytoscape edge element dict."""
    return {
        "data": {
            "id": f"e:{source}->{target}",
            "source": source,
            "target": target,
            "width": width,
            "label": label,
        },
        "classes": classes,
    }


def _widths(values):
    """Scale edge widths: 2 + 10 * |v| / max|v|. None -> 1."""
    if not values:
        return []
    abs_vals = [abs(v) if v is not None else 0 for v in values]
    max_abs = max(abs_vals) if abs_vals else 1
    if max_abs == 0:
        max_abs = 1
    return [
        1 if v is None else 2 + 10 * abs(v) / max_abs
        for v in values
    ]


_COLOR_MAP = {
    "Draft": "c-draft",
    "NBA": "c-nba",
    "Free Agency": "c-fa",
    "Else": "c-else",
}


def _color_class(label):
    return _COLOR_MAP.get(label, "c-else")


def _node_classes(kind, color_cls, value):
    parts = [kind, color_cls]
    if value is None:
        parts.append("empty")
    elif value < 0:
        parts.append("negative")
    return " ".join(parts)


def _edge_classes(value):
    if value is None:
        return "empty"
    if value < 0:
        return "negative"
    return ""


def _get_value(node, mode):
    return node.get("per_1m" if mode == "Per $1M" else "pct")


def _find_group(view, key):
    """Find a group dict in the view by its FlowView key."""
    for g in view["inflow"]:
        if g["key"] == key:
            return g, "in"
    for g in view["outflow"]:
        if g["key"] == key:
            return g, "out"
    return None, None


def _group_position(key, inflow_groups, outflow_groups):
    """Return (x, y) for a group given its key."""
    for i, g in enumerate(inflow_groups):
        if g["key"] == key:
            ys = _stack(len(inflow_groups), 120)
            return -320, ys[i]
    for i, g in enumerate(outflow_groups):
        if g["key"] == key:
            ys = _stack(len(outflow_groups), 120)
            return 320, ys[i]
    return 0, 0


def build_elements(view, mode, ui_state):
    """Build Cytoscape elements list from a FlowView dict (SPEC section 10).

    Phase 2: base map only — team node, group nodes, group edges.
    Phase 3: adds expanded children, magnifier, ghost, focus mode.
    """
    team = view["team"]
    inflow_groups = view["inflow"]
    outflow_groups = view["outflow"]

    expanded = ui_state.get("expanded") if ui_state else None
    focus = ui_state.get("focus") if ui_state else None

    if focus:
        return _build_focus(view, mode, focus, expanded)

    if expanded:
        return _build_expanded(view, mode, expanded, inflow_groups, outflow_groups)

    return _build_base(view, mode, inflow_groups, outflow_groups)


def _build_base(view, mode, inflow_groups, outflow_groups):
    """Base map: team + groups + group edges."""
    elements = []
    team = view["team"]

    team_prod = team.get("production")
    team_prod_str = _fmt_production(team_prod)
    team_prod_line = f"{team_prod_str} production pts" if team_prod_str else "\u2014 production pts"
    team_label = f"{team['name']}\n{team_prod_line}\n{_fmt_value(team, 'Per $1M')}"
    team_val = team.get("per_1m")
    elements.append(_node(
        "team", team_label, "team", "center", "",
        0, 0,
        _node_classes("team", "c-team", team_val),
    ))

    n_in = len(inflow_groups)
    in_ys = _stack(n_in, 120)
    in_values = [g.get("production") for g in inflow_groups]
    in_widths = _widths(in_values)

    for i, grp in enumerate(inflow_groups):
        x = -320
        y = in_ys[i]
        label = f"{grp['label']}\n{_fmt_value(grp, mode)}"
        color_cls = _color_class(grp["label"])
        val = _get_value(grp, mode)
        prod = grp.get("production")
        elements.append(_node(
            grp["key"], label, "group", "in", grp["label"],
            x, y, _node_classes("group", color_cls, val),
        ))
        elements.append(_edge(
            grp["key"], "team", in_widths[i], _edge_classes(prod),
            label=_fmt_production(prod),
        ))

    n_out = len(outflow_groups)
    out_ys = _stack(n_out, 120)
    out_values = [g.get("production") for g in outflow_groups]
    out_widths = _widths(out_values)

    for i, grp in enumerate(outflow_groups):
        x = 320
        y = out_ys[i]
        label = f"{grp['label']}\n{_fmt_value(grp, mode)}"
        color_cls = _color_class(grp["label"])
        val = _get_value(grp, mode)
        prod = grp.get("production")
        elements.append(_node(
            grp["key"], label, "group", "out", grp["label"],
            x, y, _node_classes("group", color_cls, val),
        ))
        elements.append(_edge(
            "team", grp["key"], out_widths[i], _edge_classes(prod),
            label=_fmt_production(prod),
        ))

    return elements


def _build_expanded(view, mode, expanded_key, inflow_groups, outflow_groups):
    """Map with one group expanded: team + groups + edges + children + magnifier."""
    elements = _build_base(view, mode, inflow_groups, outflow_groups)

    grp, side = _find_group(view, expanded_key)
    if grp is None:
        return elements

    gx, gy = _group_position(expanded_key, inflow_groups, outflow_groups)
    gval = _get_value(grp, mode)

    children = grp.get("children", [])
    n = len(children)
    x_base = -640 if side == "in" else 640
    ys = _stack(n, 90)
    child_values = [c.get("production") for c in children]
    child_widths = _widths(child_values)

    for i, child in enumerate(children):
        cx = x_base
        cy = ys[i]
        child_id = child.get("key", child["label"])
        cval = _get_value(child, mode)
        cprod = child.get("production")
        elements.append(_node(
            child_id,
            _child_label(child, mode),
            "child",
            side,
            grp["label"],
            cx, cy,
            _node_classes("child", _color_class(grp["label"]), cval),
        ))
        if side == "in":
            elements.append(_edge(
                child_id, expanded_key, child_widths[i], _edge_classes(cprod),
                label=_fmt_production(cprod),
            ))
        else:
            elements.append(_edge(
                expanded_key, child_id, child_widths[i], _edge_classes(cprod),
                label=_fmt_production(cprod),
            ))

    mag_x = gx - 105 if side == "in" else gx + 105
    mag_y = gy - 42
    elements.append(_node(
        f"mag:{expanded_key}",
        "\U0001f50d",
        "magnifier",
        side,
        grp["label"],
        mag_x, mag_y,
        "magnifier",
    ))

    return elements


def _build_focus(view, mode, focus_key, expanded_key):
    """Focus mode: only focused group, its children, edges, and ghost."""
    elements = []
    team = view["team"]

    grp, side = _find_group(view, focus_key)
    if grp is None:
        return elements

    gval = _get_value(grp, mode)

    if side == "in":
        gx = -320
        inflow_groups = view["inflow"]
        n_in = len(inflow_groups)
        in_ys = _stack(n_in, 120)
        for i, g in enumerate(inflow_groups):
            if g["key"] == focus_key:
                gy = in_ys[i]
                break
        else:
            gy = 0
    else:
        gx = 320
        outflow_groups = view["outflow"]
        n_out = len(outflow_groups)
        out_ys = _stack(n_out, 120)
        for i, g in enumerate(outflow_groups):
            if g["key"] == focus_key:
                gy = out_ys[i]
                break
        else:
            gy = 0

    label = f"{grp['label']}\n{_fmt_value(grp, mode)}"
    elements.append(_node(
        focus_key, label, "group", side, grp["label"],
        gx, gy, _node_classes("group", _color_class(grp["label"]), gval),
    ))

    children = grp.get("children", [])
    n = len(children)
    x_base = -640 if side == "in" else 640
    ys = _stack(n, 90)
    child_values = [c.get("production") for c in children]
    child_widths = _widths(child_values)

    for i, child in enumerate(children):
        cx = x_base
        cy = ys[i]
        child_id = child.get("key", child["label"])
        cval = _get_value(child, mode)
        cprod = child.get("production")
        elements.append(_node(
            child_id,
            _child_label(child, mode),
            "child",
            side,
            grp["label"],
            cx, cy,
            _node_classes("child", _color_class(grp["label"]), cval),
        ))
        if side == "in":
            elements.append(_edge(
                child_id, focus_key, child_widths[i], _edge_classes(cprod),
                label=_fmt_production(cprod),
            ))
        else:
            elements.append(_edge(
                focus_key, child_id, child_widths[i], _edge_classes(cprod),
                label=_fmt_production(cprod),
            ))

    if side == "in":
        ghost_x = gx + 200
        ghost_label = f"\u2192 {team['name']}"
        elements.append(_node(
            "ghost", ghost_label, "ghost", side, grp["label"],
            ghost_x, gy, "ghost",
        ))
        elements.append(_edge(focus_key, "ghost", 2,
                              label=_fmt_production(grp.get("production"))))
    else:
        ghost_x = gx - 200
        ghost_label = f"{team['name']} \u2192"
        elements.append(_node(
            "ghost", ghost_label, "ghost", side, grp["label"],
            ghost_x, gy, "ghost",
        ))
        elements.append(_edge("ghost", focus_key, 2,
                              label=_fmt_production(grp.get("production"))))

    return elements