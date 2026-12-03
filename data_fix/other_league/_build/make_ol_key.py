"""Write data_fix/other_league/other_league_key.csv: the allowed answers and exactly what each changes in the DB."""
import sys, csv, duckdb
OUT = sys.argv[1]
con = duckdb.connect("db/nba.duckdb", read_only=True)
teams = con.execute("select team_id, team_fullname from team order by team_id").fetchall()
max_node = con.execute("select max(node_id) from node").fetchone()[0]

H = ["kind", "code", "name", "applies_to", "country", "node_id", "db_effect", "notes"]
rows = []
A = lambda *r: rows.append(dict(zip(H, r)))

# ---- answer codes ----
A("ANSWER", "KEEP", "The current record is already right", "ARRIVAL;DEPARTURE;DRAFT_PREV", "", "",
  "no change", "use when you're confident nothing is missing")
A("ANSWER", "FROM_LEAGUE", "Came to this NBA team from a non-NBA league", "ARRIVAL", "", "",
  "stay.arrival_route='other_league'; stay.arrival_from=<node_id of league_code>", "needs league_code")
A("ANSWER", "FROM_COLLEGE", "First pro contract straight from college / high school / prep (undrafted), no league in between", "ARRIVAL", "", "",
  "stay.arrival_route='free_agency'; stay.arrival_from=NULL", "same as today for free-agent rows; fixes rows that had no route")
A("ANSWER", "FROM_NBA_TEAM", "Signed as a free agent; his previous team was an NBA team the record missed", "ARRIVAL", "", "",
  "stay.arrival_route='free_agency'; stay.arrival_from=<team.node_id of team_code>", "needs team_code")
A("ANSWER", "COMEBACK", "Returned after retiring / sitting out, without playing in any league in between", "ARRIVAL", "", "",
  "stay.arrival_route=NULL; stay.arrival_from=NULL", "the schema's comeback form")
A("ANSWER", "TO_LEAGUE", "After leaving this NBA team, his next pro stop was a non-NBA league", "DEPARTURE", "", "",
  "stay.departure_route='other_league'; stay.departure_to=<node_id of league_code>", "needs league_code; even if he later came back to the NBA")
A("ANSWER", "RETIRED", "Stopped playing pro basketball (or never played pro again)", "DEPARTURE", "", "",
  "stay.departure_route='retirement'; stay.departure_to=NULL", "includes simply never signing again")
A("ANSWER", "TO_NBA_TEAM", "His next stop was an NBA team the record missed", "DEPARTURE", "", "",
  "stay.departure_route='free_agency'; stay.departure_to=<team.node_id of team_code>", "needs team_code; rare")
A("ANSWER", "PREV_LEAGUE", "Before the draft he played professionally in a non-NBA league", "DRAFT_PREV", "", "",
  "stay.arrival_from=<node_id of league_code> (arrival_route stays 'draft')", "needs league_code (schema rule H6)")
A("ANSWER", "NO_LEAGUE", "Drafted out of college / high school / prep; no pro league before the draft", "DRAFT_PREV", "", "",
  "no change (arrival_from stays NULL)", "")
A("ANSWER", "UNKNOWN", "Not sure", "ARRIVAL;DEPARTURE;DRAFT_PREV", "", "",
  "no change", "always better than guessing")

# ---- leagues (fixed node_ids so the fix is repeatable) ----
leagues = [
 ("GLEAGUE", "NBA G League (incl. D-League)", "USA"),
 ("GLI", "G League Ignite", "USA"),
 ("OTE", "Overtime Elite", "USA"),
 ("ACB", "Liga ACB", "Spain"),
 ("LEB", "LEB Oro / Spanish lower divisions", "Spain"),
 ("LNB", "LNB Pro A (Betclic Elite)", "France"),
 ("LBA", "Lega Basket Serie A", "Italy"),
 ("BSL", "Basketbol Super Ligi", "Turkey"),
 ("GBL", "Greek Basket League", "Greece"),
 ("VTB", "VTB United League", "Russia"),
 ("ISBL", "Israeli Basketball Premier League", "Israel"),
 ("ABA", "ABA League (Adriatic)", "Balkans"),
 ("BBL", "Basketball Bundesliga", "Germany"),
 ("LKL", "Lithuanian Basketball League", "Lithuania"),
 ("PLK", "Polish Basketball League", "Poland"),
 ("BNXT", "BNXT League / Belgian & Dutch leagues", "Belgium/Netherlands"),
 ("CBA", "Chinese Basketball Association", "China"),
 ("BLG", "B.League", "Japan"),
 ("KBL", "Korean Basketball League", "South Korea"),
 ("PBA", "Philippine Basketball Association", "Philippines"),
 ("TWN", "Taiwan pro leagues (P. League+ / T1 / TPBL / SBL)", "Taiwan"),
 ("NBL", "National Basketball League (Australia, incl. NZ clubs)", "Australia"),
 ("ABL", "ASEAN Basketball League", "Southeast Asia"),
 ("LNB_ARG", "Liga Nacional de Basquet", "Argentina"),
 ("NBB", "Novo Basquete Brasil", "Brazil"),
 ("BSN", "Baloncesto Superior Nacional", "Puerto Rico"),
 ("LPB", "Liga Profesional de Baloncesto", "Venezuela"),
 ("LNBP", "Liga Nacional de Baloncesto Profesional", "Mexico"),
 ("CEBL", "Canadian Elite Basketball League", "Canada"),
 ("NBL_CAN", "National Basketball League of Canada", "Canada"),
 ("BIG3", "BIG3", "USA"),
 ("ABA_USA", "American Basketball Association (US minor league)", "USA"),
 ("BAL", "Basketball Africa League", "Africa"),
 ("MIDEAST", "Middle East leagues (Lebanon, Qatar, UAE, Bahrain, Iran, Saudi...)", "Middle East"),
 ("OTHER", "Any league not listed: write its name in league_detail", "", ),
]
for i, (code, name, country) in enumerate(leagues, start=1):
    node = "" if code == "OTHER" else max_node + i
    eff = ("create other_league(league_id, node_id, league_name) + node(node_id,'league') if missing; then point the stay at node_id"
           if code != "OTHER" else "PM/engineer reads league_detail, adds a new league row with the next free node_id, then applies")
    A("LEAGUE", code, name, "league_code", country, node, eff,
      "use the player's domestic league, not EuroLeague/EuroCup/BCL" if code not in ("GLEAGUE", "GLI", "OTE", "OTHER") else "")

# ---- NBA teams (the database's own codes) ----
for tid, full in teams:
    A("TEAM", tid, full, "team_code", "USA/Canada", "", "use team.node_id for this team_id", "use these codes exactly (BRK, CHO, PHO...)")

with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=H); w.writeheader(); w.writerows(rows)
print(len(rows), "key rows; leagues", len(leagues), "first league node", max_node + 1)
