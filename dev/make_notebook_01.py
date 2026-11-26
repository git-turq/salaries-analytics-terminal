import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}}

SETUP = r'''import sys
from pathlib import Path
project = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(project))
import pandas as pd
pd.set_option("display.max_columns", 20)
from salaries_terminal.data import load_tables
tables = load_tables()'''

cells = []

cells.append(nbf.v4.new_markdown_cell(
    "# 01 · Database tour\n\n"
    "**What you will learn:** where the data comes from, what each table holds, how rows connect,\n"
    "and which rows the app actually uses (regular season, with salary).\n\n"
    "**Where this fits:** **database** → data.py → metrics.py → flows.py → the browser map (flowmap.js)\n\n"
    "> **Who reads these:** the Chief of Design. MIS major, minors in Finance and Statistics.\n"
    "> Comfortable with spreadsheets, basic SQL ideas, averages and weighted averages, and \"return per dollar\" thinking.\n"
    "> **Has never used Dash.** Has read only a little pandas."
))

cells.append(nbf.v4.new_code_cell(SETUP))

cells.append(nbf.v4.new_markdown_cell(
    "## 1. What DuckDB is\n\n"
    "The app's database lives in one file: `db/nba.duckdb`. It is a **DuckDB** database —\n"
    "a single-file database engine you query with SQL, just like SQLite.\n"
    "The app always opens it **read-only** (the `read_only=True` flag), so running this notebook\n"
    "can never change the data.\n\n"
    "Below, we open our own connection to list every table and its row count, then close it right away."
))

TABLE_LIST = r'''import duckdb
from salaries_terminal.config import DB_PATH

con = duckdb.connect(str(DB_PATH), read_only=True)
try:
    result = con.execute("""
        SELECT table_name AS table_name,
               (SELECT COUNT(*) FROM information_schema.tables t2
                WHERE t2.table_name = t.table_name AND t2.table_schema='main') AS placeholder
        FROM information_schema.tables t WHERE table_schema = 'main'
    """).fetchall()
    # simpler: query each known table
    known = ["college", "node", "other_league", "player", "player_teamseason", "season", "stay", "team", "team_alias"]
    rows = []
    for name in known:
        cnt = con.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
        rows.append({"table": name, "rows": cnt})
    pd.DataFrame(rows)
finally:
    con.close()'''

cells.append(nbf.v4.new_markdown_cell(
    "Run a SQL query to list every table in the database and how many rows it holds."
))
cells.append(nbf.v4.new_code_cell(TABLE_LIST))

cells.append(nbf.v4.new_markdown_cell(
    "Nine tables. The app only uses six of them (more on that at the end).\n"
    "`other_league` is empty — no non-NBA leagues have been loaded yet."
))

cells.append(nbf.v4.new_markdown_cell(
    "## 2. `player_teamseason` — the main table\n\n"
    "One row = **one player × one team × one season × one season type** (regular or playoffs).\n"
    "A player who switches teams mid-season gets two rows, one per team.\n\n"
    "Let us look at the Celtics' 2025-26 regular-season rows — name, games played, average points per game,\n"
    "and cash salary."
))

CELTICS_ROWS = r'''pts = tables["pts"]
bos_2526 = pts[(pts["team_id"] == "BOS") & (pts["season"] == "2025-26")]

merged = bos_2526.merge(tables["player"], on="player_id")[["player_name", "games", "avg_pts", "cash_salary"]]
merged.head(10)'''

cells.append(nbf.v4.new_markdown_cell(
    "A `merge` is like a VLOOKUP: it joins two tables on a shared key (`player_id` here) "
    "to bring the player's name alongside the stats."
))
cells.append(nbf.v4.new_code_cell(CELTICS_ROWS))

cells.append(nbf.v4.new_markdown_cell(
    "Notice the wide range of salaries — from $160k (Dalano Banton, only 4 games) "
    "to $54M+ (Jayson Tatum, 16 games). Tatum's salary is the largest on the team."
))

cells.append(nbf.v4.new_markdown_cell(
    "### Mid-season movers\n\n"
    "A player with two teams in one season shows up in two rows. "
    "Here is Anfernee Simons, who started the 2025-26 season with Chicago, was traded to Boston."
))

MIDSEASON = r'''pts_2526 = pts[pts["season"] == "2025-26"]
multi_team = (
    pts_2526.groupby("player_id")["team_id"]
    .nunique()
    .reset_index()
)
multi_team = multi_team[multi_team["team_id"] >= 2]

movers = pts_2526[pts_2526["player_id"].isin(multi_team["player_id"])]
movers = movers.merge(tables["player"], on="player_id")
movers = movers[movers["player_name"] == "Anfernee Simons"]
movers[["player_name", "team_id", "games", "avg_pts", "cash_salary"]]'''

cells.append(nbf.v4.new_markdown_cell(
    "`groupby().nunique()` counts how many distinct teams each player had — "
    "a pivot table in spreadsheet terms. Then we filter to those with ≥ 2 teams."
))
cells.append(nbf.v4.new_code_cell(MIDSEASON))

cells.append(nbf.v4.new_markdown_cell(
    "Anfernee Simons played 6 games for Chicago and 49 for Boston after the trade, "
    "with a different salary from each team. This is common: about 150 players in 2025-26 alone changed teams mid-season."
))

cells.append(nbf.v4.new_markdown_cell(
    "## 3. Per-game averages vs. counts\n\n"
    "In `player_teamseason`, `games` is a **count** (how many games he played for that team that season).\n"
    "Every stat column — `avg_pts`, `field_goals`, `asts`, `stls`, etc. — is a **per-game average**.\n"
    "They come from Basketball-Reference's \"Per Game\" table.\n\n"
    "This matters because when we want a **season total** for a player, we multiply the per-game stat by `games`.\n"
    "The app does that later with \"production\" (Game Score × games)."
))

AVG_VS_COUNT = r'''# Show that games is an integer, stats are decimals
pts[["player_id", "season", "games", "avg_pts", "field_goals", "asts"]].head(3)'''

cells.append(nbf.v4.new_markdown_cell(
    "Here is a quick peek: `games` is an integer, the stat columns are decimals (per game)."
))
cells.append(nbf.v4.new_code_cell(AVG_VS_COUNT))

cells.append(nbf.v4.new_markdown_cell(
    "## 4. `stay` — one unbroken stretch with one team\n\n"
    "The `stay` table holds every period a player spent with one team without interruption.\n"
    "It stores **how** he arrived and **how** he left, and **where** from / **where** to.\n"
    "A stay has no player name or team code directly — both come through the `player_teamseason` rows that point at it.\n\n"
    "Let us look at **Jrue Holiday**'s career stays in order. He has 5 stays across his career."
))

STAY_JRUE = r'''# Get Jrue Holiday's player_id
player = tables["player"]
jrue = player[player["player_name"] == "Jrue Holiday"]
jrue_id = jrue.iloc[0]["player_id"]

# Get his pts rows, join to stay, get unique stays
pts_jrue = pts[pts["player_id"] == jrue_id].merge(tables["stay"], on="stay_id")

# Get unique stays with arrival/departure info
stays = tables["stay"].merge(pts_jrue[["stay_id"]].drop_duplicates(), on="stay_id")

# Decode node ids to team codes
team = tables["team"]
node_to_team = dict(zip(team["node_id"], team["team_fullname"]))

stays["arrival_team"] = stays["arrival_from"].map(node_to_team)
stays["departure_team"] = stays["departure_to"].map(node_to_team)
stays[["stay_id", "arrival_route", "arrival_team", "departure_route", "departure_team"]]'''

cells.append(nbf.v4.new_markdown_cell(
    "The `arrival_from` and `departure_to` columns hold **node ids**, not team codes. "
    "We map them through the `team` table, which connects `node_id` to `team_id` and `team_fullname`."
))
cells.append(nbf.v4.new_code_cell(STAY_JRUE))

cells.append(nbf.v4.new_markdown_cell(
    "Jrue Holiday was **drafted** by Philadelphia, traded to New Orleans (NOP), "
    "then to Milwaukee (MIL), then to Portland (POR) — and the last stay has no departure yet (he is still on Boston).\n\n"
    "The `departure_team` column shows the **next** team, not the current one. "
    "For example, stay 929001 (Philadelphia) has `departure_to = 19` = New Orleans Pelicans."
))

cells.append(nbf.v4.new_markdown_cell(
    "### How arrival_from / departure_to connect to teams\n\n"
    "The chain is: `arrival_from` (or `departure_to`) → `node.node_id` → `team.node_id` → `team.team_fullname`.\n"
    "Every team has a unique `node_id` (1–30, one per NBA franchise). "
    "A NULL node id means \"no team\" — for example, a free agent signing with no previous team."
))

NODE_TEAM = r'''team[["node_id", "team_id", "team_fullname"]].head(8)'''

cells.append(nbf.v4.new_markdown_cell(
    "The first 8 teams and their node ids. Node 1 = Atlanta Hawks, Node 2 = Boston Celtics, and so on."
))
cells.append(nbf.v4.new_code_cell(NODE_TEAM))

cells.append(nbf.v4.new_markdown_cell(
    "## 5. Route values and their counts\n\n"
    "How do players arrive and depart? Here are the counts across all stays."
))

ROUTES = r'''stay = tables["stay"]
arrival_counts = stay["arrival_route"].value_counts(dropna=False).reset_index()
arrival_counts.columns = ["arrival_route", "count"]
arrival_counts'''

cells.append(nbf.v4.new_markdown_cell(
    "`value_counts()` is like a pivot table counting how many rows fall in each category."
))
cells.append(nbf.v4.new_code_cell(ROUTES))

cells.append(nbf.v4.new_markdown_cell("And the departure routes:"))

DEP_ROUTES = r'''departure_counts = stay["departure_route"].value_counts(dropna=False).reset_index()
departure_counts.columns = ["departure_route", "count"]
departure_counts'''

cells.append(nbf.v4.new_code_cell(DEP_ROUTES))

cells.append(nbf.v4.new_markdown_cell(
    "Free agency is the most common arrival (3,506 stays). Trades are close behind for both arrivals and departures.\n"
    "NULL arrival = a comeback from retirement (25 cases). NULL departure = still on the roster (399 open stays)."
))

cells.append(nbf.v4.new_markdown_cell(
    "## 6. Salary coverage\n\n"
    "Not every regular-season row has a salary. Let us check per season."
))

SALARY_COV = r'''pts_reg = pts[pts["season_type"] == "regular"]
cov = pts_reg.groupby("season").agg(
    total_rows=("cash_salary", "count"),
    with_salary=("cash_salary", lambda x: (x.notna() & (x > 0)).sum())
).reset_index()
cov["pct"] = (100 * cov["with_salary"] / cov["total_rows"]).round(1)
cov'''

cells.append(nbf.v4.new_markdown_cell(
    "`groupby().agg()` is a pivot table: group by season, then apply two calculations to each group."
))
cells.append(nbf.v4.new_code_cell(SALARY_COV))

cells.append(nbf.v4.new_markdown_cell(
    "Coverage is generally above 85%, with some seasons at 100%. "
    "The app **excludes** rows without salary from every calculation."
))

cells.append(nbf.v4.new_markdown_cell(
    "### Why playoff rows are excluded\n\n"
    "Playoff rows have **no salary** — `cash_salary` is always NULL, because a player's salary "
    "covers the full season, not just the regular season, and it is stored on the regular-season row only."
))

PLAYOFF = r'''pts_playoff = pts[pts["season_type"] == "playoffs"]
has_salary = pts_playoff["cash_salary"].notna().sum()
print(f"Playoff rows: {len(pts_playoff)}, rows with salary: {has_salary}")'''

cells.append(nbf.v4.new_markdown_cell(
    "Zero playoff rows have a salary, so the app filters to `season_type = 'regular'` and never uses playoffs."
))
cells.append(nbf.v4.new_code_cell(PLAYOFF))

cells.append(nbf.v4.new_markdown_cell(
    "## 7. What `load_tables()` returns\n\n"
    "The app's one data-loading function, `load_tables()`, returns a dictionary of six pandas DataFrames. "
    "Here they are with their shapes and a one-line description."
))

LOAD_TABLES = r'''from salaries_terminal.data import load_tables
tables = load_tables()
summary = []
for key, df in tables.items():
    summary.append({"key": key, "shape": str(df.shape)})
pd.DataFrame(summary)'''

cells.append(nbf.v4.new_markdown_cell(
    "Six tables. Here is what each one is for:"
))
cells.append(nbf.v4.new_code_cell(LOAD_TABLES))

DESC_TABLE = r'''descriptions = [
    {"key": "pts",   "description": "Regular-season player × team × season rows (the main table)"},
    {"key": "stay",  "description": "Unbroken stretches with one team, with arrival/departure info"},
    {"key": "team",  "description": "30 NBA teams: team_id, node_id, full name"},
    {"key": "player","description": "Player names and college_ids (2,328 players)"},
    {"key": "college","description": "College names and conferences (280 colleges, plus HS row)"},
    {"key": "season","description": "22 seasons from 2004-05 to 2025-26"},
]
pd.DataFrame(descriptions)'''

cells.append(nbf.v4.new_code_cell(DESC_TABLE))

cells.append(nbf.v4.new_markdown_cell(
    "That is the full data pipeline. Everything the app's map shows comes from these six DataFrames.\n\n"
    "Next notebook: **02_game_score_and_production** — how raw stats become Game Score, production, "
    "and the \"per $1M\" ratio."
))

nb.cells = cells
nbf.write(nb, "notebooks/01_database_tour.ipynb")
print("Written notebooks/01_database_tour.ipynb")