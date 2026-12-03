"""Page layout for the NBA Salary-Production Tool (SPEC v0.0.3 §6)."""

from dash import dcc, html

from salaries_terminal.branding import get_branding
from salaries_terminal.config import DEFAULT_TEAM, DEFAULT_START, DEFAULT_END, METRICS
from salaries_terminal.data import load_tables


_seasons = sorted(load_tables()["season"]["season"].tolist())
_branding = get_branding()
_teams_sorted = sorted(_branding["teams"].items(), key=lambda t: t[1]["full"])

TEAM_OPTIONS = [
    {
        "label": html.Span(
            [html.Img(src=info["logo"], className="h-5 w-5 object-contain"),
             html.Span(info["full"])],
            className="flex items-center gap-2",
        ),
        "value": tid,
        "search": info["full"],
    }
    for tid, info in _teams_sorted
]

SEASON_OPTIONS = [{"label": s, "value": s} for s in _seasons]


def build_layout():
    return html.Div(
        id="season-preview",
        className="season-preview bg-canvas font-sans text-ink antialiased",
        **{"data-view": "flow"},
        children=[
            html.Header(
                className="flex items-center gap-3 whitespace-nowrap border-b border-line bg-bar px-3 py-2.5 overflow-x-auto",
                children=[
                    html.Div(
                        [html.Img(src="/assets/sptlogo/spt_mark.png", alt="SPT logo", className="h-[22px] w-auto"),
                         html.Div("NBA Salary-Production Tool", className="text-[14px] font-semibold tracking-[-0.01em]")],
                        className="mr-1 flex shrink-0 items-center gap-2",
                    ),
                    html.Div(
                        className="flex items-center gap-2",
                        children=[
                            html.Span("Team", className="ctl-label"),
                            html.Div(dcc.Dropdown(
                                id="team",
                                options=TEAM_OPTIONS,
                                value=DEFAULT_TEAM,
                                clearable=False,
                                searchable=True,
                                className="",
                            ), className="w-[190px] shrink-0 text-[13px]"),
                        ],
                    ),
                    html.Div(
                        className="flex items-center gap-2",
                        children=[
                            html.Span("Seasons", className="ctl-label"),
                            html.Div(dcc.Dropdown(
                                id="season-start",
                                options=SEASON_OPTIONS,
                                value=DEFAULT_START,
                                clearable=False,
                                className="",
                            ), className="w-[108px] shrink-0 text-[13px]"),
                            html.Span("\u2013", className="text-ink-3"),
                            html.Div(dcc.Dropdown(
                                id="season-end",
                                options=SEASON_OPTIONS,
                                value=DEFAULT_END,
                                clearable=False,
                                className="",
                            ), className="w-[108px] shrink-0 text-[13px]"),
                        ],
                    ),
                    html.Div(
                        className="flow-control flex items-center gap-2",
                        children=[
                            html.Span("per $1M", className="ctl-label"),
                            dcc.Checklist(
                                id="per-1m",
                                options=[{"label": "per $1M", "value": "on"}],
                                value=[],
                                className="switch-wrap",
                            ),
                        ],
                    ),
                    html.Div(
                        className="flow-control flex items-center gap-2",
                        children=[
                            html.Span("Outflow", className="ctl-label"),
                            dcc.RadioItems(
                                id="outflow-basis",
                                options=[
                                    {"label": "For team", "value": "For team"},
                                    {"label": "For next team", "value": "For next team"},
                                ],
                                value="For team",
                                className="seg",
                                inline=True,
                            ),
                        ],
                    ),
                    html.Div(
                        className="flow-control flex items-center gap-2",
                        children=[
                            html.Span("Separate FA", className="ctl-label"),
                            dcc.Checklist(
                                id="separate-fa",
                                options=[{"label": "Separate FA", "value": "on"}],
                                value=["on"],
                                className="switch-wrap",
                            ),
                        ],
                    ),
                    html.Div(
                        className="flow-control flex items-center gap-2",
                        children=[
                            html.Span("Names", className="ctl-label"),
                            dcc.RadioItems(
                                id="names",
                                options=[
                                    {"label": "Full", "value": "full"},
                                    {"label": "Nickname", "value": "nick"},
                                ],
                                value="full",
                                className="seg",
                                inline=True,
                            ),
                        ],
                    ),
                    html.Div(
                        className="flow-control ml-auto flex items-center gap-2",
                        children=[
                            html.Button(
                                id="btn-guide",
                                className="tool",
                                children=[
                                    html.Img(src="/assets/icons/guide.svg", className="h-4 w-4"),
                                    "Guide",
                                ],
                            ),
                        ],
                    ),
                ],
            ),
            html.Main(
                className="season-preview-main",
                children=[
                    html.Div(id="title-row", className="title-metric season-preview-controls relative z-10 flex items-center gap-2.5", children=[
                        html.Div(dcc.Dropdown(id="metric", value="production", clearable=False, searchable=False,
                                              options=[{"label": v[3], "value": k} for k, v in METRICS.items()]),
                                 className="metric-wrap"),
                        html.Span("flow", className="flow-control text-[26px] font-semibold tracking-[-0.015em] text-ink"),
                        html.Button(
                            "Compare seasons",
                            id="compare-seasons",
                            className="tool",
                            n_clicks=0,
                            **{"aria-controls": "season-comparison", "aria-expanded": "false"},
                        ),
                    ]),
                    html.Section(
                        id="season-comparison",
                        className="season-comparison",
                        hidden=True,
                        **{"aria-label": "Season comparison"},
                    ),
                    html.Div(
                        id="map-area",
                        className="season-preview-map",
                        hidden=False,
                        style={"position": "relative", "contain": "paint"},
                        children=[
                            html.Div(id="flow-map", className="absolute inset-0"),
                            html.Aside(
                                id="side-panel",
                                className="panel guide right-0 top-0 bottom-0 w-[380px] translate-x-full overflow-y-auto border-l border-line px-6 py-5",
                                children=[
                                    html.Div(
                                        className="flex items-center justify-between",
                                        children=[
                                            html.H2("Guide", className="text-[15px] font-semibold"),
                                            html.Button(
                                                "\u2715",
                                                id="close-guide",
                                                className="text-ink-3 hover:text-ink",
                                            ),
                                        ],
                                    ),
                                    html.Div(id="guide-body"),
                                ],
                            ),
                        ],
                    ),
                ],
            ),
            dcc.Store(id="flow-view"),
            dcc.Store(id="branding", data=_branding),
            html.Div(id="flow-map-status", hidden=True),
        ],
    )
