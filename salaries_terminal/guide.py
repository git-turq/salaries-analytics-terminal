"""Guide panel content builder (SPEC v0.0.3 §7.1)."""

from dash import html


def build_guide(view, branding, names):
    team_id = view["team"]["team_id"]
    team_info = branding["teams"][team_id]
    nick = team_info["nick"]

    inflow_sorted = sorted(view["inflow"], key=lambda g: -(g["production"] or 0))
    big = inflow_sorted[0]
    big_label = "Other" if big["label"] == "Else" else big["label"]

    return [
        html.H3("Reading the map"),
        html.P(
            f"The {nick} sit in the middle. The left side shows where the "
            "roster's production came from; the right side shows where "
            "departing players took theirs. A thicker band means more "
            "production. Click a group to open its teams. The magnifier "
            "zooms into that one group and shows every source in it."
        ),
        html.H3("Production points"),
        html.P(
            "Every player-season gets a Game Score, John Hollinger's "
            "one-number summary of a box score, then is multiplied by "
            "games played."
        ),
        html.Div(
            children=[
                "Game Score = PTS + 0.4·FG − 0.7·FGA − 0.4·(FTA − FT)",
                html.Br(),
                "\u00a0\u00a0+ 0.7·ORB + 0.3·DRB + STL + 0.7·AST",
                html.Br(),
                "\u00a0\u00a0+ 0.7·BLK − 0.4·PF − TOV",
            ],
            className="calc",
        ),
        html.P(
            "Example: Jayson Tatum, Celtics, 2023-24 (per-game averages).",
            className="mt-2",
        ),
        html.Div(
            children=[
                "26.9 + 3.64 − 13.51 − 0.44 + 0.63 + 2.16",
                html.Br(),
                "\u00a0\u00a0+ 1.00 + 3.43 + 0.42 − 0.80 − 2.50",
                html.Br(),
                "= 20.93 Game Score",
                html.Br(),
                "\u00a0\u00a0\u00d7 74 games = ",
                html.B("1,548.8 production pts"),
            ],
            className="calc",
        ),
        html.H3("% of team"),
        html.P("A box's production divided by the team's total for the seasons picked."),
        html.Div(
            f"{big_label}: {_fmt(big['production'])} \u00f7 {_fmt(view['team']['production'])} = {_fmt_pct(big['pct'])}",
            className="calc",
        ),
        html.H3("Outflow: for team vs. for next team"),
        html.P(
            children=[
                html.B("For team", className="font-medium text-ink"),
                " counts what departing players produced here before "
                "leaving. ",
                html.B("For next team", className="font-medium text-ink"),
                " counts what they produced at the team they joined, "
                "inside the same seasons, so players who left in the "
                "last season show nothing yet. In this mode the "
                "percentages still divide by this team's total, so they "
                "don't add to 100%.",
            ]
        ),
        html.H3("Separate FA"),
        html.P(
            "On: free-agent signings get their own group. Off: they fold "
            "into NBA (from another team) or Other (no previous team)."
        ),
        html.H3('"+ more"'),
        html.P(
            "Each group shows its six largest sources; the rest are "
            "combined into one box. Click it to list them all."
        ),
        html.H3("What's left out"),
        html.P(
            f"Regular season only. Player-seasons with no recorded salary are "
            f"left out ({view['team']['excluded_no_salary']} in this view)."
        ),
    ]


def _fmt(p):
    if p is None:
        return chr(0x2014)
    return f"{round(p):,}"


def _fmt_pct(p):
    if p is None:
        return chr(0x2014)
    return f"{p:.1f}%"