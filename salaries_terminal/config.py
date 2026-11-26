"""Constants for the Salaries Analytics Terminal (SPEC v0.0.3)."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "db" / "nba.duckdb"

APP_TITLE = "Salaries Analytics Terminal"

DEFAULT_TEAM = "BOS"
DEFAULT_START = "2023-24"
DEFAULT_END = "2025-26"

TOP_N_CHILDREN = 6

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

GOOGLE_FONTS_URL = "https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=DM+Mono:wght@400;500&display=swap"