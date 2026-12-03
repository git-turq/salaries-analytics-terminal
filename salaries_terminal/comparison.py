"""A side-by-side view of the selected stat for each season."""

import math

from dash import html

from salaries_terminal.flows import summarize_team, team_window_rows


def build_season_comparison(tables, view):
    team = view["team"]
    params = view["params"]
    start, end = params["start"], params["end"]
    metric = params["metric"]
    unit, unit_long = params["unit"], params["unit_long"]
    calendar = tables["season"]["season"]
    seasons = sorted(calendar[calendar.between(start, end)])
    if not seasons:
        return [html.P("No seasons in this range.")]

    rows = team_window_rows(tables, team["team_id"], start, end, metric=metric)
    summaries = {season: summarize_team(group) for season, group in rows.groupby("season")}
    labels = (f"Total {unit_long}", f"{unit_long.capitalize()} per $1M", "Top 3 share", "Top 3 players")

    columns = []
    for season in seasons:
        summary = summaries.get(season, {})
        total = summary.get("production")
        rate = summary.get("per_1m")
        share = summary.get("top_three_share_pct")
        players = summary.get("top_players", [])
        leaders = html.Ol([
            html.Li([
                html.Span(player["name"]),
                html.Span(f'{math.floor(player["production"] + 0.5):,} {unit}', className="comparison-value"),
            ])
            for player in players
        ]) if players else "—"
        columns.append((
            f"{math.floor(total + 0.5):,} {unit}" if total is not None else "—",
            f"{rate:,.1f}" if rate is not None else "—",
            f"{share:.1f}%" if share is not None else "—",
            leaders,
        ))

    heading = [
        html.H2(f"{team['name']} season comparison"),
        html.P(f"Regular season · {unit_long.capitalize()}"),
    ]
    if params["start"] == params["end"]:
        heading.append(html.P("Select a wider season range to compare multiple years."))

    table = html.Table([
        html.Thead(html.Tr([
            html.Th("Metric", scope="col"),
            *[html.Th(season, scope="col") for season in seasons],
        ])),
        html.Tbody([
            html.Tr([html.Th(label, scope="row"), *[html.Td(value) for value in values]])
            for label, values in zip(labels, zip(*columns))
        ]),
    ], **{"aria-label": "Season totals and player leaders"})
    return [*heading, html.Div(
        table,
        className="comparison-scroll",
        tabIndex=0,
        role="region",
        **{"aria-label": "Scroll to compare seasons"},
    )]
