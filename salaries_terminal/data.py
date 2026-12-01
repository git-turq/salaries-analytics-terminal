import functools

import duckdb
import pandas as pd

from salaries_terminal.config import DB_PATH

STAT_COLS = [
    "avg_pts", "field_goals", "fg_att", "fre_att", "free_thr",
    "off_rb", "def_rb", "stls", "asts", "blks", "fouls", "tnvs",
    "tot_rb", "thr_pt", "minutes_played",
    "games", "cash_salary",
]


@functools.lru_cache(maxsize=1)
def load_tables() -> dict:
    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        pts = con.execute(
            "SELECT * FROM player_teamseason WHERE season_type = 'regular'"
        ).df()
        stay = con.execute("SELECT * FROM stay").df()
        team = con.execute(
            "SELECT team_id, node_id, team_fullname FROM team"
        ).df()
        player = con.execute(
            "SELECT player_id, player_name, college_id FROM player"
        ).df()
        college = con.execute(
            "SELECT college_id, college_conf FROM college"
        ).df()
        season = con.execute(
            "SELECT season FROM season ORDER BY season"
        ).df()
        other_league = con.execute(
            "SELECT league_id, node_id, league_name FROM other_league"
        ).df()
    finally:
        con.close()

    pts[STAT_COLS] = pts[STAT_COLS].astype(float)

    return {
        "pts": pts,
        "stay": stay,
        "team": team,
        "player": player,
        "college": college,
        "season": season,
        "other_league": other_league,
    }