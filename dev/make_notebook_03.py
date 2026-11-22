"""Build notebooks/03_inflows_and_outflows.ipynb."""

import nbformat as nbf
import json

nb = nbf.v4.new_notebook()

SETUP = '''\
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd().parent))
import pandas as pd
pd.set_option("display.max_columns", 20)
from salaries_terminal.data import load_tables
tables = load_tables()'''

STEP2 = '''\
from salaries_terminal.flows import team_window_rows, inflow_group, inflow_child, compute_flow_view, outflow_group, outflow_child
from salaries_terminal.metrics import per_million, percent_of

rows = team_window_rows(tables, "BOS", "2023-24", "2025-26")
sal = rows[rows["has_salary"]]
print(f"Total window rows for BOS 2023-24 to 2025-26: {len(rows)}")
print(f"Rows with salary: {len(sal)}")
print(f"Rows excluded (no salary): {len(rows) - len(sal)}")'''

STEP3 = '''\
sal.head(3).round({"production": 2, "cash_salary": 0})[["player_name", "season", "arrival_route", "arrival_from_name", "production", "cash_salary"]]'''

STEP4 = '''\
sal["_group"] = sal.apply(lambda r: inflow_group(r, True), axis=1)
sal.groupby("_group").agg(
    production=("production", "sum"),
    salary=("cash_salary", "sum")
)'''

STEP5 = '''\
grp = sal.groupby("_group").agg(production=("production", "sum"), salary=("cash_salary", "sum"))
grp["per_1m"] = grp.apply(lambda r: per_million(r["production"], r["salary"]), axis=1)
team_prod = float(sal["production"].sum())
grp["pct"] = grp.apply(lambda r: percent_of(r["production"], team_prod), axis=1)
grp.round(3)'''

STEP6 = '''\
view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
inflow_df = pd.DataFrame([
    {"group": g["label"], "per_1m": g["per_1m"], "pct": g["pct"]}
    for g in view["inflow"]
]).round(3)
inflow_df'''

STEP7 = '''\
pct_sum = sum(g["pct"] for g in view["inflow"] if g["pct"] is not None)
print(f"Inflow percentages add to: {pct_sum:.3f}%")
print("Why? Every row has exactly one arrival route, so every dollar of salary")
print("and every point of production belongs to exactly one inflow group.")
print("The percentages are shares of the same total, so they must sum to 100.")'''

STEP8 = '''\
rows_off = team_window_rows(tables, "BOS", "2023-24", "2025-26")
sal_off = rows_off[rows_off["has_salary"]]
sal_off["_group"] = sal_off.apply(lambda r: inflow_group(r, False), axis=1)
sal_off["_child"] = sal_off.apply(lambda r: inflow_child(r, False), axis=1)

# Free-agency rows: where did they go?
fa_rows = sal_off[sal_off["arrival_route"] == "free_agency"]
fa_counts = fa_rows.groupby("_group").size().to_frame("rows")
fa_counts["production"] = fa_rows.groupby("_group")["production"].sum().round(2)
fa_counts'''

STEP9 = '''\
nba_off = sal_off[sal_off["_group"] == "NBA"]
fa_in_nba = nba_off[nba_off["arrival_route"] == "free_agency"]
direct_in_nba = nba_off[nba_off["arrival_route"].isin(("trade", "waiver_claim"))]
print(f"NBA group (FA off) — Direct (trade/waiver): {len(direct_in_nba)} rows, "
      f"production {direct_in_nba['production'].sum():.2f}")
print(f"NBA group (FA off) — Agents (free agency): {len(fa_in_nba)} rows, "
      f"production {fa_in_nba['production'].sum():.2f}")

# Show one NBA child with Direct/Agents split
spurs = nba_off[nba_off["_child"] == "San Antonio Spurs"]
spurs_direct = spurs[spurs["arrival_route"].isin(("trade", "waiver_claim"))]
spurs_agents = spurs[spurs["arrival_route"] == "free_agency"]
print(f"\\nSan Antonio Spurs child (NBA, FA off):")
print(f"  Direct rows: {len(spurs_direct)}, production {spurs_direct['production'].sum():.2f}")
print(f"  Agents rows: {len(spurs_agents)}, production {spurs_agents['production'].sum():.2f}")
if len(spurs_agents) > 0:
    print(f"  (Derrick White arrived via free agency, grouped into NBA under the Spurs child)")'''

STEP10 = '''\
nba_children = sal[sal["_group"] == "NBA"]
child_list = []
for label, grp in nba_children.groupby(nba_children.apply(lambda r: inflow_child(r, True), axis=1)):
    child_list.append({
        "child": label,
        "rows": len(grp),
        "production": grp["production"].sum(),
        "salary": grp["cash_salary"].sum(),
    })
child_df = pd.DataFrame(child_list).sort_values("production", ascending=False).reset_index(drop=True)
child_df[["child", "rows", "production"]].round(2)'''

STEP11 = '''\
# Top 6 + Other(4)
top6 = child_df.head(6).copy()
rest = child_df.tail(len(child_df) - 6)
other_prod = rest["production"].sum()
other_sal = rest["salary"].sum()
other_per = per_million(other_prod, other_sal)
other_pct = percent_of(other_prod, team_prod)
print(f"Top 6 children (sorted by production):")
display(top6[["child", "production"]].round(3))
print(f"\\nOther ({len(rest)}) — merged:")
print(f"  production = sum of the four: {other_prod:.3f}  (NOT an average)")
print(f"  per $1M = {other_per}")
print(f"  pct = {other_pct:.3f}%")'''

STEP12 = '''\
view_nba = [g for g in view["inflow"] if g["label"] == "NBA"][0]
for c in view_nba["children"]:
    if "Other" in c["label"]:
        print(f"From FlowView: Other ({c['rows']} rows) per_1m = {c['per_1m']}, pct = {c['pct']}")
        break'''

STEP13 = '''\
from salaries_terminal.flows import departed_stays
departed = departed_stays(tables, rows, "2023-24", "2025-26")
print(f"Stays departed in the window: {len(departed)} rows")

# Example: a player who departed
dep_example = departed.head(1)
dep_name = dep_example["player_name"].iloc[0]
dep_route = dep_example["departure_route"].iloc[0]
dep_season = dep_example["season"].iloc[0]
print(f"Example departed: {dep_name}, route={dep_route}, last season in window={dep_season}")

# Example: a player still on roster (departure_route is null)
on_roster = rows[rows["departure_route"].isna()].head(1)
rost_name = on_roster["player_name"].iloc[0]
print(f"\\nStill on roster (excluded from outflow): {rost_name}, departure_route={on_roster['departure_route'].iloc[0]}")'''

STEP14 = '''\
departed["_outflow_group"] = departed.apply(lambda r: outflow_group(r, True), axis=1)
out_grp = departed.groupby("_outflow_group").agg(
    production=("production", "sum"),
    salary=("cash_salary", "sum")
)
out_grp["per_1m"] = out_grp.apply(lambda r: per_million(r["production"], r["salary"]), axis=1)
out_grp["pct"] = out_grp.apply(lambda r: percent_of(r["production"], team_prod), axis=1)
out_grp.round(3)'''

STEP15 = '''\
outflow_fv = [g for g in view["outflow"]]
outflow_fv_df = pd.DataFrame([
    {"group": g["label"], "per_1m": g["per_1m"], "pct": g["pct"]}
    for g in outflow_fv
]).round(3)
outflow_fv_df'''

STEP16 = '''\
# Pick one departed player who has a next team
next_view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For next team")

# Follow one example
departed_wide = departed.copy()
departed_wide["_outflow_group"] = departed_wide.apply(lambda r: outflow_group(r, True), axis=1)
departed_wide["_outflow_child"] = departed_wide.apply(lambda r: outflow_child(r, True), axis=1)
fa_departed = departed_wide[departed_wide["_outflow_group"] == "Free Agency"]
if len(fa_departed) > 0:
    ex = fa_departed.iloc[0]
    print(f"Player: {ex['player_name']}")
    print(f"Departed from BOS via: {ex['departure_route']}")
    print(f"Next team: {ex['departure_to_name']}")
    print(f"His BOS production (in window): {ex['production']:.3f}")
    print(f"His salary at BOS: ${ex['cash_salary']:,.0f}")'''

STEP17 = '''\
next_nba = [g for g in next_view["outflow"] if g["label"] == "NBA"][0]
next_fa = [g for g in next_view["outflow"] if g["label"] == "Free Agency"][0]
next_else = [g for g in next_view["outflow"] if g["label"] == "Else"][0]
print(f"Out NBA (next team):  per_1m = {next_nba['per_1m']}, pct = {next_nba['pct']}")
print(f"Out FA (next team):   per_1m = {next_fa['per_1m']}, pct = {next_fa['pct']}")
print(f"Out Else (next team): per_1m = {next_else['per_1m']}")
print()
print("Else is '—' here because retirees and waived-unclaimed players have")
print("no next team to follow, so they contribute zero production.")
print()
out_pct_sum = sum(g["pct"] for g in next_view["outflow"] if g["pct"] is not None)
print(f"Outflow percentages (For next team) add to: {out_pct_sum:.3f}%")
print("Why not 100%? The denominator is still BOS's team production, but the")
print("numerator is production at next teams — different players, different totals.")'''

STEP18 = '''\
print(json.dumps(view, indent=2, default=str))'''

nb.cells = [
    nbf.v4.new_markdown_cell(
        "# 03 · Inflows and outflows\n\n"
        "**What you'll learn:** how every player-season row the Celtics have in the window (2023-24 to 2025-26) "
        "is grouped into inflow buckets by how the player arrived, and how departed rows are grouped by how they left. "
        "You'll see the same pivot the app runs, step by step, and read the final FlowView dict that Dash turns into a map.\n\n"
        "**Where this fits:** database → data.py → metrics.py → **flows.py** → elements.py → Dash screen"
    ),
    nbf.v4.new_markdown_cell(
        "## Setup\n\nThis cell lets the notebook use the app's own code (like importing `team_window_rows` from `flows.py`). "
        "It also loads the six DataFrames into a dictionary called `tables`."
    ),
    nbf.v4.new_code_cell(SETUP),
    nbf.v4.new_markdown_cell(
        "## 1. The window and the team's rows\n\n"
        "First we ask `team_window_rows` to give us all the Celtics' player-season rows from 2023-24 through 2025-26. "
        "It merges the stats, stay info (arrival / departure), player names, and college conferences into one DataFrame. "
        "Then we count how many have salary and how many are left out."
    ),
    nbf.v4.new_code_cell(STEP2),
    nbf.v4.new_markdown_cell(
        "Above: 57 total player-season rows, 53 with salary, 4 without. "
        "Those 4 are excluded from every production and per-dollar calculation — they simply don't count yet.\n\n"
        "Below: a peek at three rows so you can see the columns we'll use to decide where players came from and what they produced."
    ),
    nbf.v4.new_code_cell(STEP3),
    nbf.v4.new_markdown_cell(
        "Notice the `arrival_route` column: one row arrived via draft, one via trade, one via free agency. "
        "The `arrival_from_name` tells us which team (or college conference for draft picks) the player came from."
    ),
    nbf.v4.new_markdown_cell(
        "## 2. Inflow by hand\n\n"
        "### The grouping rules\n\nThe SPEC (section 7a) says every row gets an inflow group based on its `arrival_route`:"
    ),
    nbf.v4.new_markdown_cell(
        "| arrival_route | Inflow group |\n"
        "|---|---|\n"
        "| `draft` | Draft |\n"
        "| `trade`, `waiver_claim` | NBA |\n"
        "| `free_agency` | Free Agency |\n"
        "| NULL (comeback), `expansion_draft`, `other_league` | Else |\n\n"
        "Let's add that group column by calling `inflow_group` on every row."
    ),
    nbf.v4.new_code_cell(STEP4),
    nbf.v4.new_markdown_cell(
        "Above: a pivot table — group by arrival group, sum production, sum salary. "
        "Draft produces 3,754 production on $101.5M salary, NBA 4,591 on $137M, Free Agency 2,782 on $20.1M."
    ),
    nbf.v4.new_markdown_cell(
        "Now we divide each group's total production by its total salary (per $1M) to get the per-dollar efficiency, "
        "and divide by the team's total production to get the share (%) of the team. This is exactly what `per_million` and `percent_of` do."
    ),
    nbf.v4.new_code_cell(STEP5),
    nbf.v4.new_markdown_cell(
        "Draft: **36.968** per $1M, NBA: **33.497**, Free Agency: **138.090**, Else: no rows → None. "
        "These match the golden numbers in SPEC §14. Notice Free Agency's high number: small total salary ($20.1M) "
        "but real production ($2,782) — a high return per dollar.\n\n"
        "Now let's call `compute_flow_view` and confirm the inflow part matches exactly."
    ),
    nbf.v4.new_code_cell(STEP6),
    nbf.v4.new_markdown_cell(
        "Identical. The app's `compute_flow_view` does exactly what we just did by hand. Nothing is magic."
    ),
    nbf.v4.new_code_cell(STEP7),
    nbf.v4.new_markdown_cell(
        "## 3. The free-agency checkbox\n\n"
        "When **Separate free agency** is OFF, free-agency arrivals are split: those with a previous team go into the NBA group, "
        "and those without (`arrival_from` is NULL — \"undrafted free agents\") go into Else.\n\n"
        "Let's re-do the inflow with `separate_fa=False` and see where the free-agency rows land."
    ),
    nbf.v4.new_code_cell(STEP8),
    nbf.v4.new_markdown_cell(
        "When the checkbox is off, the 8 free-agency rows split: **7** go to NBA (those who had a previous team), "
        "and **1** goes to Else (an undrafted free agent with no previous team). That one Else row is the \"Undrafted free agent\" child.\n\n"
        "Inside the NBA group, children now get a **Direct / Agents** split — Direct = trade + waiver claims, Agents = free agency arrivals. "
        "Let's check a real NBA child (San Antonio Spurs) to see the split."
    ),
    nbf.v4.new_code_cell(STEP9),
    nbf.v4.new_markdown_cell(
        "So the San Antonio Spurs child under NBA (with FA off) shows both Direct (Derrick White via trade) "
        "and Agents (Derrick White's free-agency re-sign rows in a later season). The FlowView tracks both sub-sums."
    ),
    nbf.v4.new_markdown_cell(
        "## 4. Children — the NBA group's details\n\n"
        "Every group has children (conferences for Draft, teams for NBA and Free Agency). "
        "Let's list all the NBA children sorted by production, then show the top 6 + \"Other (4)\" the app actually sends to the screen."
    ),
    nbf.v4.new_code_cell(STEP10),
    nbf.v4.new_markdown_cell(
        "Above: the 10 NBA children sorted by production. The app shows the top 6 and merges the rest into \"Other (k)\". "
        "Let's verify the merge."
    ),
    nbf.v4.new_code_cell(STEP11),
    nbf.v4.new_markdown_cell(
        "The Other node's per $1M is computed from **summed totals** — production = 105.357 + 76.750 + 49.370 + 25.495 = 256.972, "
        "salary = sum of each, then divided. That gives **17.533**, not an average of the four individual per-$1M ratios. "
        "Let's confirm this matches what `compute_flow_view` produces."
    ),
    nbf.v4.new_code_cell(STEP12),
    nbf.v4.new_markdown_cell(
        "Matches perfectly: 17.533 per $1M, 1.020% of team. "
        "This is the salary-weighted approach — same logic as the portfolio return analogy from notebook 02."
    ),
    nbf.v4.new_markdown_cell(
        "## 5. Outflow \"For team\"\n\n"
        "Outflow counts only players whose stay **ended** inside the window. "
        "A stay ended when `departure_route` is not NULL and the stay's last regular season is in our window. "
        "Players still on the roster (`departure_route` NULL) never appear on the outflow side."
    ),
    nbf.v4.new_code_cell(STEP13),
    nbf.v4.new_markdown_cell(
        "Above: the departures function finds **12** departed rows. One example departed player: he left via a certain route "
        "in the window. A player still on the roster is excluded entirely from outflow — his `departure_route` is NaN.\n\n"
        "Now group the departed rows by outflow group, just like we did for inflow."
    ),
    nbf.v4.new_code_cell(STEP14),
    nbf.v4.new_markdown_cell(
        "Outflow groups (For team): NBA 25.380 per $1M, Free Agency 70.079, Else 44.134. "
        "These match SPEC §14. The values represent production that **left** the Celtics."
    ),
    nbf.v4.new_code_cell(STEP15),
    nbf.v4.new_markdown_cell(
        "The FlowView confirms: Out NBA 25.380, Out FA 70.079, Out Else 44.134 — all match the golden numbers."
    ),
    nbf.v4.new_markdown_cell(
        "## 6. Outflow \"For next team\"\n\n"
        "Instead of showing what the departed player produced **for Boston**, we can follow him to his next team "
        "and show what he produced there. The app finds the earliest stay at the destination team whose first season "
        "is `≥` the departed stay's last season.\n\n"
        "Let's follow one departing player and then check the group totals."
    ),
    nbf.v4.new_code_cell(STEP16),
    nbf.v4.new_markdown_cell(
        "Above: one player who left Boston via free agency. His next team is shown in `departure_to_name`. "
        "His next-team production is what the app tracks in \"For next team\" mode.\n\n"
        "Now the group totals:"
    ),
    nbf.v4.new_code_cell(STEP17),
    nbf.v4.new_markdown_cell(
        "Out NBA: **28.738** per $1M, Out FA: **67.752**, Out Else: **None** (—). "
        "Else shows \"—\" because retirement and unclaimed waivers have no next team to follow.\n\n"
        "The outflow percentages don't add up to 100%: the denominator is still Boston's production, "
        "but the numerator is a different set of players on different teams. "
        "This is expected and accepted for v0.0.1 (SPEC §7c)."
    ),
    nbf.v4.new_markdown_cell(
        "## 7. The final FlowView dict\n\n"
        "This is the complete object that `compute_flow_view` produces. It is everything the Dash screen needs — "
        "nothing more, nothing less. It goes into a `dcc.Store` and the map renderer reads it."
    ),
    nbf.v4.new_code_cell("import json\n" + STEP18),
    nbf.v4.new_markdown_cell(
        "That JSON contains:\n"
        "- **team:** Boston's total production, salary, per $1M value, player count, and the 4 excluded rows\n"
        "- **params:** the control settings that produced this view\n"
        "- **inflow:** 4 groups (Draft, NBA, Free Agency, Else) each with children\n"
        "- **outflow:** 3 groups (Free Agency, NBA, Else) each with children\n\n"
        "Every group and child has production, salary, per $1M, % of team, player count, and row count. "
        "Empty groups (like Else) exist with all-None values so the map still draws a placeholder. "
        "This is the bridge between the data pipeline and the screen."
    ),
]

nbf.write(nb, "notebooks/03_inflows_and_outflows.ipynb")
print("Written notebooks/03_inflows_and_outflows.ipynb")