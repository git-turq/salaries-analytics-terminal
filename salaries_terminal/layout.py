"""Page layout for the Salaries Analytics Terminal (SPEC v0.0.3 §6)."""

from dash import dcc, html

from salaries_terminal.branding import get_branding
from salaries_terminal.config import DEFAULT_TEAM, DEFAULT_START, DEFAULT_END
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
        className="grid h-screen grid-rows-[auto_1fr] bg-canvas font-sans text-ink antialiased",
        children=[
            html.Header(
                className="flex items-center gap-4 whitespace-nowrap border-b border-line bg-bar px-4 py-2.5",
                children=[
                    html.Div(
                        "Salaries Analytics Terminal",
                        className="text-[15px] font-semibold tracking-[-0.01em]",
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
                            ), className="w-[230px] shrink-0 text-[13px]"),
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
                            ), className="w-[120px] shrink-0 text-[13px]"),
                            html.Span("\u2013", className="text-ink-3"),
                            html.Div(dcc.Dropdown(
                                id="season-end",
                                options=SEASON_OPTIONS,
                                value=DEFAULT_END,
                                clearable=False,
                                className="",
                            ), className="w-[120px] shrink-0 text-[13px]"),
                        ],
                    ),
                    html.Div(
                        className="flex items-center gap-2",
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
                        className="flex items-center gap-2",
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
                        className="flex items-center gap-2",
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
                        className="ml-auto flex items-center gap-2",
                        children=[
                            html.Button(
                                id="btn-guide",
                                className="tool",
                                children=[
                                    html.Img(src="/assets/icons/guide.svg", className="h-4 w-4"),
                                    "Guide",
                                ],
                            ),
                            html.Button(
                                id="btn-under",
                                className="tool px-2",
                                title="Under panel",
                                children=[
                                    html.Img(src="/assets/icons/panel-under.svg", className="h-4 w-4"),
                                ],
                            ),
                        ],
                    ),
                ],
            ),
            html.Main(
                id="map-area",
                className="relative overflow-hidden",
                children=[
                    html.H1(
                        "production flow",
                        className="pointer-events-none absolute left-6 top-4 z-10 text-[26px] font-semibold tracking-[-0.015em] text-ink",
                    ),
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
                    html.Aside(
                        id="under-panel",
                        className="panel bottom-0 left-0 right-0 h-[210px] translate-y-full border-t border-line px-6 py-4",
                        children=[
                            html.Div(
                                className="flex items-center justify-between",
                                children=[
                                    html.H2("Under panel", className="text-[13px] font-semibold text-ink-2"),
                                    html.Button(
                                        "\u2715",
                                        id="close-under",
                                        className="text-ink-3 hover:text-ink",
                                    ),
                                ],
                            ),
                            html.P("Empty for now.", className="mt-2 text-[13px] text-ink-3"),
                        ],
                    ),
                ],
            ),
            dcc.Store(id="flow-view"),
            dcc.Store(id="branding", data=_branding),
            html.Div(id="flow-map-status", hidden=True),
        ],
    )