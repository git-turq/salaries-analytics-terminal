"""One-off: measure the real post-fix counts against PLAN A3."""

import duckdb

c = duckdb.connect("db/nba.duckdb", read_only=True)
q = c.execute
arr_route = q("SELECT count(*) FROM stay WHERE arrival_route='other_league'").fetchone()[0]
dep_route = q("SELECT count(*) FROM stay WHERE departure_route='other_league'").fetchone()[0]
both = q("SELECT count(*) FROM stay WHERE arrival_route='other_league' AND departure_route='other_league'").fetchone()[0]
or_union = q("SELECT count(*) FROM stay WHERE arrival_route='other_league' OR departure_route='other_league'").fetchone()[0]
arr_from_league = q(
    "SELECT count(*) FROM stay WHERE arrival_from IN (SELECT node_id FROM other_league)"
).fetchone()[0]
draft_from_league = q(
    "SELECT count(*) FROM stay WHERE arrival_route='draft' AND "
    "arrival_from IN (SELECT node_id FROM other_league)").fetchone()[0]
print("arrival_route='other_league':", arr_route, "(expect 269 FROM_LEAGUE stays)")
print("departure_route='other_league':", dep_route, "(expect 891 TO_LEAGUE stays)")
print("both routes other_league:", both)
print("OR union:", or_union)
print("arrival_from -> league node:", arr_from_league, "(expect 401 = 269 + 132 PREV_LEAGUE)")
print("  of which draft-route (PREV_LEAGUE):", draft_from_league, "(expect 132)")
c.close()
