"""Constants for the Salaries Analytics Terminal (SPEC v0.0.1 sections 4 and 11)."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "db" / "nba.duckdb"

APP_TITLE = "Salaries Analytics Terminal"

DEFAULT_TEAM = "BOS"
DEFAULT_START = "2023-24"
DEFAULT_END = "2025-26"

TOP_N_CHILDREN = 6

MODE_PER = "Per $1M"
MODE_PCT = "% of team"

OUT_FOR_TEAM = "For team"
OUT_FOR_NEXT = "For next team"

GAME_SCORE_WEIGHTS = {
    "avg_pts": 1.0,
    "field_goals": 0.4,
    "fg_att": -0.7,
    "fre_att": -0.4,
    "free_thr": 0.4,
    "off_rb": 0.7,
    "def_rb": 0.3,
    "stls": 1.0,
    "asts": 0.7,
    "blks": 0.7,
    "fouls": -0.4,
    "tnvs": -1.0,
}

# Node fill / border colors (SPEC section 11). The Chief may change these after
# the pilot; they all live here and in styles.py's use of them.
COLORS = {
    "text": "#343a40",
    "page_background": "#f8f9fa",
    "edge": "#ced4da",
    "edge_negative": "#f1aeb5",
    "magnifier_border": "#adb5bd",
    "empty_text": "#adb5bd",
    "ghost_border": "#ced4da",
    "ghost_text": "#868e96",
    "c-team": {"fill": "#cfe2ff", "border": "#9ec5fe"},
    "c-draft": {"fill": "#d1f2e1", "border": "#a3e4c1"},
    "c-nba": {"fill": "#e2d9f3", "border": "#c5b3e6"},
    "c-fa": {"fill": "#ffe5d0", "border": "#fecba1"},
    "c-else": {"fill": "#e9ecef", "border": "#ced4da"},
}
