"""Build data_fix/other_league/other_league_questions.csv from db/nba.duckdb (read-only)."""
import sys, re, duckdb, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
OUT = sys.argv[1]
con = duckdb.connect("db/nba.duckdb", read_only=True)

# one row per stay with player, team, season span, age
st = con.execute("""
  select s.stay_id, pt.player_id, any_value(pt.team_id) team_id,
         min(pt.season) first_season, max(pt.season) last_season, max(pt.age) age_last,
         s.arrival_date, s.arrival_route, s.arrival_from, s.departure_date, s.departure_route, s.departure_to
  from stay s join player_teamseason pt on pt.stay_id = s.stay_id and pt.season_type = 'regular'
  group by all""").df()
pl = con.execute("""select p.player_id, p.player_name, p.birth_year, p.birth_country, p.college_id,
                    c.college_fullname from player p left join college c using (college_id)""").df()
tm = con.execute("select team_id, node_id, team_fullname from team").df()
node2team = dict(zip(tm.node_id, tm.team_id)); team_name = dict(zip(tm.team_id, tm.team_fullname))
st = st.merge(pl, on="player_id", how="left")
st["team"] = st.team_id.map(team_name)
st = st.sort_values(["player_id", "first_season", "stay_id"]).reset_index(drop=True)

# previous / next NBA stay of the same player
st["prev_nba"] = ""; st["next_nba"] = ""
for pid, g in st.groupby("player_id"):
    idx = list(g.index)
    for k, i in enumerate(idx):
        if k > 0:
            p = st.loc[idx[k-1]]; st.at[i, "prev_nba"] = f"{p.team_id} (last season {p.last_season})"
        if k < len(idx) - 1:
            n = st.loc[idx[k+1]]; st.at[i, "next_nba"] = f"{n.team_id} (from {n.first_season})"

def fd(d):
    return "unknown date" if pd.isna(d) else pd.Timestamp(d).strftime("%Y-%m-%d")

def route_txt(route, node):
    if pd.isna(route): return "none recorded"
    t = node2team.get(node) if pd.notna(node) else None
    return f"{route} ({t})" if t else f"{route} (no team)"

draft_prev = set()
for (d,) in con.execute("select detail from meta.load_issues where check_code='draft_prev_league_unknown'").fetchall():
    m = re.search(r"stay (\d+)", d)
    if m: draft_prev.add(int(m.group(1)))

def college(r):
    if pd.isna(r.college_id): return "none listed"
    return r.college_fullname or "college id %d" % r.college_id

rows = []
for r in st.itertuples():
    base = dict(player_id=r.player_id, player_name=r.player_name, birth_year=r.birth_year,
                birth_country=r.birth_country, college=college(r), stay_id=r.stay_id, team=r.team_id,
                team_name=r.team, first_season=r.first_season, last_season=r.last_season,
                age_last_season=r.age_last, prev_nba_stay=r.prev_nba or "none", next_nba_stay=r.next_nba or "none")
    intl = (r.birth_country not in ("United States", None) and pd.notna(r.birth_country)) or pd.isna(r.college_id)
    # ARRIVAL: free agent with no previous NBA team, or no route at all
    if (r.arrival_route == "free_agency" and pd.isna(r.arrival_from)) or pd.isna(r.arrival_route):
        rows.append(dict(question_id=f"A-{r.stay_id}", question_type="ARRIVAL",
                         priority="HIGH" if intl else "NORMAL",
                         current_record=f"arrival {route_txt(r.arrival_route, r.arrival_from)} on {fd(r.arrival_date)}", **base))
    # DRAFT_PREV: drafted, earlier league unknown
    if r.arrival_route == "draft" and r.stay_id in draft_prev:
        rows.append(dict(question_id=f"P-{r.stay_id}", question_type="DRAFT_PREV",
                         priority="HIGH" if intl else "NORMAL",
                         current_record=f"drafted {fd(r.arrival_date)}; previous league unknown", **base))
    # DEPARTURE: retirement, waived with no next team, or closed with no route
    if (r.departure_route == "retirement" or (r.departure_route == "waived" and pd.isna(r.departure_to))
            or (pd.isna(r.departure_route) and pd.notna(r.departure_date))):
        age = r.age_last if pd.notna(r.age_last) else 99
        pri = "HIGH" if age <= 30 else ("LOW" if age >= 34 else "NORMAL")
        rows.append(dict(question_id=f"D-{r.stay_id}", question_type="DEPARTURE", priority=pri,
                         current_record=f"departure {route_txt(r.departure_route, r.departure_to)} on {fd(r.departure_date)}", **base))

q = pd.DataFrame(rows)
cols = ["question_id", "question_type", "priority", "player_name", "player_id", "birth_year", "birth_country",
        "college", "team", "team_name", "stay_id", "first_season", "last_season", "age_last_season",
        "current_record", "prev_nba_stay", "next_nba_stay"]
q = q[cols].sort_values(["player_name", "player_id", "stay_id", "question_type"]).reset_index(drop=True)
q["age_last_season"] = q["age_last_season"].astype("Int64"); q["birth_year"] = q["birth_year"].astype("Int64")
q.to_csv(OUT, index=False, encoding="utf-8-sig")
print(len(q), "questions;", q.player_id.nunique(), "players")
print(q.question_type.value_counts().to_string()); print(q.groupby(["question_type", "priority"]).size().to_string())
print(q.head(4).to_string())
