"""Page layout for the Salaries Analytics Terminal (SPEC v0.0.1 section 9).

Phase 1: static layout with placeholder network, no callbacks.
"""

from dash import dcc, html
import dash_cytoscape as cyto
import dash_mantine_components as dmc

from salaries_terminal.config import DEFAULT_TEAM, DEFAULT_START, DEFAULT_END
from salaries_terminal.data import load_tables
from salaries_terminal.styles import STYLESHEET

_tables = load_tables()
_team_df = _tables["team"]
_season_df = _tables["season"]

TEAMS = sorted(
    (row["team_id"], row["team_fullname"])
    for _, row in _team_df.iterrows()
)
TEAM_DATA = [{"value": tid, "label": name} for tid, name in TEAMS]

SEASONS = _season_df["season"].tolist()
SEASON_DATA = [{"value": s, "label": s} for s in SEASONS]


def build_layout():
    # Panels start retracted (Chief's request: the map fills the screen);
    # the two title-row buttons bring the empty side/under panels back.
    return dmc.MantineProvider(
        html.Div(
            [
                dmc.Group(
                    [
                        dmc.Title("Salaries Analytics Terminal", order=3),
                        dmc.Group(
                            [
                                dmc.Button(
                                    "Side panel",
                                    id="toggle-side",
                                    variant="subtle",
                                    size="xs",
                                ),
                                dmc.Button(
                                    "Under panel",
                                    id="toggle-under",
                                    variant="subtle",
                                    size="xs",
                                ),
                            ],
                            gap="xs",
                        ),
                    ],
                    justify="space-between",
                    style={"padding": "12px 12px 0 12px"},
                ),
                html.Div(
                    [
                        # -- Left column (70%) --
                        html.Div(
                            [
                                # Main panel (70% height of left column)
                                dmc.Paper(
                                    [
                                        # Controls row 1
                                        dmc.Group(
                                            [
                                                dmc.Select(
                                                    id="team-select",
                                                    label="Team",
                                                    data=TEAM_DATA,
                                                    value=DEFAULT_TEAM,
                                                    searchable=True,
                                                    allowDeselect=False,
                                                    size="sm",
                                                    style={"width": 200},
                                                ),
                                                dmc.Select(
                                                    id="metric-select",
                                                    label="Metric",
                                                    data=[{"value": "game_score",
                                                           "label": "Game Score per $1M"}],
                                                    value="game_score",
                                                    allowDeselect=False,
                                                    size="sm",
                                                    style={"width": 220},
                                                ),
                                                dmc.Group(
                                                    [
                                                        dmc.Text("Mode", size="sm"),
                                                        dmc.SegmentedControl(
                                                            id="mode-control",
                                                            data=["Per $1M", "% of team"],
                                                            value="Per $1M",
                                                            size="sm",
                                                        ),
                                                    ],
                                                    gap="xs",
                                                ),
                                            ],
                                            gap="md",
                                            mb="xs",
                                        ),
                                        # Controls row 2
                                        dmc.Group(
                                            [
                                                dmc.Select(
                                                    id="season-start",
                                                    label="Season start",
                                                    data=SEASON_DATA,
                                                    value=DEFAULT_START,
                                                    allowDeselect=False,
                                                    size="sm",
                                                    style={"width": 160},
                                                ),
                                                dmc.Select(
                                                    id="season-end",
                                                    label="Season end",
                                                    data=SEASON_DATA,
                                                    value=DEFAULT_END,
                                                    allowDeselect=False,
                                                    size="sm",
                                                    style={"width": 160},
                                                ),
                                                dmc.Group(
                                                    [
                                                        dmc.Text("Outflow", size="sm"),
                                                        dmc.SegmentedControl(
                                                            id="outflow-basis",
                                                            data=["For team", "For next team"],
                                                            value="For team",
                                                            size="sm",
                                                        ),
                                                    ],
                                                    gap="xs",
                                                ),
                                            ],
                                            gap="md",
                                            mb="xs",
                                        ),
                                        # Controls row 3
                                        dmc.Group(
                                            [
                                                dmc.Checkbox(
                                                    id="separate-fa",
                                                    label="Separate free agency",
                                                    checked=True,
                                                    size="sm",
                                                ),
                                                dmc.Text(
                                                    id="excluded-note",
                                                    children="",
                                                    size="xs",
                                                    c="dimmed",
                                                ),
                                                dmc.Button(
                                                    "← Back to full map",
                                                    id="back-button",
                                                    variant="light",
                                                    size="xs",
                                                    style={"display": "none"},
                                                ),
                                            ],
                                            gap="md",
                                            mb="sm",
                                        ),
                                        # Map fills remaining space
                                        html.Div(
                                            cyto.Cytoscape(
                                                id="flow-map",
                                                layout={
                                                    "name": "preset",
                                                    "fit": True,
                                                    "padding": 30,
                                                },
                                                style={"width": "100%", "height": "100%"},
                                                stylesheet=STYLESHEET,
                                                elements=[],
                                                autoungrabify=True,
                                                userZoomingEnabled=False,
                                                userPanningEnabled=False,
                                                boxSelectionEnabled=False,
                                                responsive=True,
                                            ),
                                            style={"flex": "1", "minHeight": 0},
                                        ),
                                    ],
                                    withBorder=True,
                                    style={
                                        "flex": "7",
                                        "display": "flex",
                                        "flexDirection": "column",
                                        "minHeight": 0,
                                        "padding": "8px 12px",
                                    },
                                ),
                                # Under panel (30% height of left column)
                                dmc.Paper(
                                    id="under-panel",
                                    withBorder=True,
                                    style={
                                        "display": "none",
                                    },
                                ),
                            ],
                            style={
                                "flex": "1",
                                "display": "flex",
                                "flexDirection": "column",
                                "minHeight": 0,
                            },
                        ),
                        # -- Side panel (30%) --
                        dmc.Paper(
                            id="side-panel",
                            withBorder=True,
                            style={
                                "display": "none",
                            },
                        ),
                    ],
                    style={
                        "flex": "1",
                        "display": "flex",
                        "flexDirection": "row",
                        "minHeight": 0,
                        "gap": "12px",
                        "padding": "12px",
                    },
                ),
                # Stores
                dcc.Store(id="flow-view"),
                dcc.Store(id="ui-state", data={"expanded": None, "focus": None}),
                dcc.Store(id="panel-state", data={"side": False, "under": False}),
            ],
            style={
                "height": "100vh",
                "display": "flex",
                "flexDirection": "column",
                "overflow": "hidden",
            },
        ),
    )