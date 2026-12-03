"""Phase 0 data sanity check: opens db/nba.duckdb read-only and prints a few numbers."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import duckdb

from salaries_terminal.config import DB_PATH

con = duckdb.connect(str(DB_PATH), read_only=True)
try:
    n_regular = con.execute(
        "SELECT COUNT(*) FROM player_teamseason WHERE season_type = 'regular'"
    ).fetchone()[0]
    print(f"regular-season rows in player_teamseason: {n_regular} (expect 12592)")

    row = con.execute(
        """
        SELECT COUNT(*), COUNT(cash_salary)
        FROM player_teamseason
        WHERE season_type = 'regular'
          AND team_id = 'BOS'
          AND season >= '2023-24' AND season <= '2025-26'
        """
    ).fetchone()
    print(f"BOS regular rows 2023-24..2025-26: {row[0]} (expect 58), with salary: {row[1]} (expect 54)")

    df = con.execute(
        """
        SELECT avg_pts FROM player_teamseason
        WHERE season_type = 'regular' AND avg_pts IS NOT NULL
        LIMIT 1
        """
    ).df()
    value = df["avg_pts"].iloc[0]
    print(f"type of one avg_pts value as loaded by .df(): {type(value)} (expect numpy.float64 with duckdb 2.0.1)")
finally:
    con.close()
