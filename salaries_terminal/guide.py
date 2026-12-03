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
            f"The {nick} card in the middle shows the team total for the selected stat and seasons. "
            "The left side groups players by how they arrived. The right side groups departures by "
            "where they went. Thicker bands represent larger totals. Click a group to see its "
            "sources or destinations, or use the magnifier to focus on that group."
        ),
        html.H3("Top 3 players and share"),
        html.P(
            "The team card ranks players by their totals for the selected stat across the entire "
            "season range. Top 3 share divides the sum of those three players' totals by the team "
            "total. The list shows each player's name and total. When a player changes teams, "
            "each team gets credit for the stats he recorded there."
        ),
        html.P(
            "Top 3 uses raw stat totals even when per $1M is on. A larger share means more of the "
            "selected stat came from three players. If the team total is zero or negative, the "
            "share is unavailable."
        ),
        html.H3("Compare seasons"),
        html.P(
            "Choose a team, stat, and season range, then click Compare seasons next to the stat menu. "
            "Each season has its own column with the stat total, the rate per $1M, the Top 3 share, "
            "and the three leaders and their totals. The players are ranked separately each season, "
            "so the names can change from one column to the next."
        ),
        html.P(
            "Scroll sideways for longer ranges. Click Back to flow map to see the combined totals "
            "and Top 3 for the entire range using your same selections."
        ),
        html.H3("Production points"),
        html.P(
            "The app calculates John Hollinger's Game Score from each player's per-game box-score "
            "averages, then multiplies it by games played for that team and season."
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
        html.H3("The stat menu"),
        html.P(
            "Use the stat menu above the map to choose production points, points, rebounds, assists, "
            "steals, blocks, three-pointers made (3PM), or minutes. The app multiplies each "
            "per-game average by games played to estimate the total."
        ),
        html.H3("% of team"),
        html.P("A box's production divided by the team's total for the seasons picked."),
        html.Div(
            f"{big_label}: {_fmt(big['production'])} \u00f7 {_fmt(view['team']['production'])} = {_fmt_pct(big['pct'])}",
            className="calc",
        ),
        html.H3("Outflow settings"),
        html.P(
            children=[
                html.B("For team", className="font-medium text-ink"),
                " counts what departing players produced here before "
                "leaving. ",
                html.B("For next team", className="font-medium text-ink"),
                " counts the stats recorded on their next NBA team within the selected seasons. "
                "A midseason move can contribute to both views. Both modes use the selected "
                "team's total as the denominator. The next-team shares can add up to more or "
                "less than 100%.",
            ]
        ),
        html.H3("Separate FA"),
        html.P(
            "Turn this on to show Free Agency as its own group on both sides. With it off, "
            "free-agent departures are grouped under NBA. Free-agent arrivals go under NBA "
            "when the data records a previous team and under Other otherwise."
        ),
        html.H3("Per $1M in salary"),
        html.P(
            "This divides the selected stat total by recorded salary in millions. Only rows with "
            "a recorded salary are used in that rate. On the map, 1.2× team means the group "
            "produced 20% more per $1M than the team's rate. The map hides groups and source or "
            "destination boxes with less than $500,000 in recorded salary when this mode is on."
        ),
        html.H3('"+ more"'),
        html.P(
            "Groups with more than seven entries show the six largest entries and a combined "
            "box for the rest. Click that box to list them all."
        ),
        html.H3("Other leagues"),
        html.P(
            'Other on the came-from side includes players who arrived from '
            'leagues outside the NBA, including the G League and international leagues. '
            'On the went-to side it includes players who left for them. Draft '
            'can show the pro league a player came from before the draft. '
            'These moves come from a one-time research pass done for this '
            'project. Treat any single move as a best estimate.'
        ),
        html.H3("Kept \u00b7 left"),
        html.P(
            "With Outflow set to For team and per $1M off, the full map shows how much of "
            "the selected stat came from player stints that ended in the chosen seasons. "
            "Left is the share from those departures. Kept is the rest. With Minutes selected, "
            "the figures show how much playing time came from stints that ended."
        ),
        html.H3("What's left out"),
        html.P(
            "The data covers the regular season. Player-seasons with missing salaries count "
            f"toward totals and shares. This selection has {view['team']['excluded_no_salary']} "
            "such rows. Totals estimated from rounded per-game averages can differ slightly "
            "from published totals."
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
