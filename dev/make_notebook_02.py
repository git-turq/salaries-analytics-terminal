"""Build notebooks/02_game_score_and_production.ipynb."""

import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}}

cells = []

# ---------------------------------------------------------------------------
# Title
# ---------------------------------------------------------------------------
cells.append(nbf.v4.new_markdown_cell(
    "# 02 · Game Score and production per $1M\n\n"
    "**What you will learn:** How a single player's per-game stats become a "
    "Game Score, then season production, then a \"per $1M\" return ratio. "
    "You will see the Chief's own formula worked through by hand for a real "
    "Celtics player, then the same calculation done by the app's code to prove "
    "nothing is hidden. Finally you will see two known quirks (negative scores "
    "and tiny salaries exploding the ratio) left for a later version.\n\n"
    "**Where this fits:**\n\n"
    "`database → data.py → **metrics.py** → flows.py → the browser map (flowmap.js)`"
))

# ---------------------------------------------------------------------------
# First code cell — setup
# ---------------------------------------------------------------------------
cells.append(nbf.v4.new_markdown_cell(
    "### Setup: loading data and the app's own code\n\n"
    "The cell below adds the project folder to Python's import path (so we can "
    "call the same functions the app uses), imports pandas, and loads the six "
    "database tables into memory.  Everything from here on uses the same data "
    "the app sees at startup."
))
cells.append(nbf.v4.new_code_cell(
    """import sys
from pathlib import Path
project = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(project))
import pandas as pd
pd.set_option("display.max_columns", 20)
from salaries_terminal.data import load_tables
tables = load_tables()
# Merge pts with player table so we can filter by player name
pts = tables["pts"].merge(tables["player"], on="player_id", how="left")"""
))

# ---------------------------------------------------------------------------
# Section 1: the Chief's formula
# ---------------------------------------------------------------------------
cells.append(nbf.v4.new_markdown_cell(
    "## 1. The Chief's Game Score formula\n\n"
    "The Chief wrote this on page 4 of his handwritten notes:\n\n"
    "```\n"
    "game_score = avg_pts\n"
    "           + 0.4 * field_goals\n"
    "           - 0.7 * fg_att\n"
    "           - 0.4 * (fre_att - free_thr)\n"
    "           + 0.7 * off_rb\n"
    "           + 0.3 * def_rb\n"
    "           + stls\n"
    "           + 0.7 * asts\n"
    "           + 0.7 * blks\n"
    "           - 0.4 * fouls\n"
    "           - tnvs\n"
    "```\n\n"
    "\"Variables are straight from the database, the DuckDB.\"  "
    "Here is how each term in the formula maps to a database column "
    "in the `player_teamseason` table:\n\n"
    "| Formula term | Database column | Weight | What it is |\n"
    "|---|---|---|---|\n"
    "| avg_pts | `avg_pts` | +1.0 | Points per game |\n"
    "| 0.4 × field_goals | `field_goals` | +0.4 | Field goals made per game |\n"
    "| \u22120.7 × fg_att | `fg_att` | \u22120.7 | Field goals attempted (penalty for missing) |\n"
    "| \u22120.4 × (fre_att \u2212 free_thr) | `fre_att`, `free_thr` | \u22120.4 each | Free-throw attempts minus makes (penalty for missing free throws) |\n"
    "| +0.7 × off_rb | `off_rb` | +0.7 | Offensive rebounds per game |\n"
    "| +0.3 × def_rb | `def_rb` | +0.3 | Defensive rebounds per game |\n"
    "| +1.0 × stls | `stls` | +1.0 | Steals per game |\n"
    "| +0.7 × asts | `asts` | +0.7 | Assists per game |\n"
    "| +0.7 × blks | `blks` | +0.7 | Blocks per game |\n"
    "| \u22120.4 × fouls | `fouls` | \u22120.4 | Personal fouls per game |\n"
    "| \u22121.0 × tnvs | `tnvs` | \u22121.0 | Turnovers per game |\n\n"
    "The weights live in `config.py` as a dictionary called `GAME_SCORE_WEIGHTS`, "
    "and `metrics.py` applies them with a one-line loop. The next section "
    "walks through that loop by hand."
))

# ---------------------------------------------------------------------------
# Section 2: Game Score by hand for one Celtics row
# ---------------------------------------------------------------------------
cells.append(nbf.v4.new_markdown_cell(
    "## 2. Game Score computed by hand for one real Celtics row\n\n"
    "Let us pick one Celtics player-season from the data. "
    "I will show you the per-game columns, multiply each by its weight, "
    "and add them up \u2014 exactly like filling in a spreadsheet cell by cell."
))
cells.append(nbf.v4.new_code_cell(
    """# Grab the Celtics rows only and pick a familiar name from 2025-26
bos = pts[pts["team_id"] == "BOS"]
row = bos[(bos["player_name"] == "Jayson Tatum") & (bos["season"] == "2025-26")].iloc[0].to_dict()
# Show the stat columns that go into Game Score
stat_cols = ["avg_pts", "field_goals", "fg_att", "fre_att", "free_thr",
             "off_rb", "def_rb", "stls", "asts", "blks", "fouls", "tnvs"]
pd.DataFrame({k: [round(row[k], 3)] for k in stat_cols})"""
))

cells.append(nbf.v4.new_markdown_cell(
    "Those are Jayson Tatum's per-game averages for the 2025-26 season (regular season). "
    "Each is a per-game number straight from the database."
))
cells.append(nbf.v4.new_code_cell(
    """# Multiply each column by its weight, show the contribution
weights = {
    "avg_pts": 1.0, "field_goals": 0.4, "fg_att": -0.7,
    "fre_att": -0.4, "free_thr": 0.4,
    "off_rb": 0.7, "def_rb": 0.3, "stls": 1.0, "asts": 0.7,
    "blks": 0.7, "fouls": -0.4, "tnvs": -1.0,
}
contribs = []
for col, w in weights.items():
    val = row[col]
    contribs.append({"Column": col, "Value": round(val, 3),
                      "Weight": w, "Contribution": round(val * w, 3)})
contrib_df = pd.DataFrame(contribs)
contrib_df"""
))

cells.append(nbf.v4.new_code_cell(
    """# Sum the contributions to get Game Score
hand_score = round(contrib_df["Contribution"].sum(), 3)
hand_score"""
))

cells.append(nbf.v4.new_markdown_cell(
    "Look at the **Contribution** column: the sum at the bottom is the Game Score \u2014 "
    "one number that combines every stat into a single measure of per-game performance.  "
    "Now let us check that the app\u2019s own `add_game_score` function gives the same number."
))
cells.append(nbf.v4.new_code_cell(
    """# Now use the app's add_game_score function \u2014 should match exactly
from salaries_terminal.metrics import add_game_score
pts_clean = tables["pts"].copy()
pts_scored = add_game_score(pts_clean)
# Merge back with player names for display
pts_scored = pts_scored.merge(tables["player"], on="player_id", how="left")
app_score = pts_scored[
    (pts_scored["team_id"] == "BOS") &
    (pts_scored["player_name"] == "Jayson Tatum") &
    (pts_scored["season"] == row["season"])
]["game_score"].iloc[0]
print(f"By hand:        {hand_score}")
print(f"add_game_score: {round(app_score, 3)}")
print(f"Match: {abs(hand_score - app_score) < 0.001}")"""
))

cells.append(nbf.v4.new_markdown_cell(
    "The two numbers match.  `add_game_score` is doing exactly the same "
    "multiplication-and-sum loop we just did, just wrapped in a function call."
))

# ---------------------------------------------------------------------------
# Section 3: Season production
# ---------------------------------------------------------------------------
cells.append(nbf.v4.new_markdown_cell(
    "## 3. Season production = Game Score \u00d7 games\n\n"
    "Game Score is a **per-game** stat.  A player who played 70 games "
    "contributes far more to a team than one who played 10 \u2014 even if "
    "they have the same per-game score.  To capture that, we multiply "
    "Game Score by `games` (games played for that team).\n\n"
    "The result is called **season production**.  Think of it as "
    "\"total value delivered over the season.\""
))
cells.append(nbf.v4.new_code_cell(
    """# Show Tatum's games, Game Score, and season production
tatum_row = pts_scored[
    (pts_scored["team_id"] == "BOS") &
    (pts_scored["player_name"] == "Jayson Tatum")
]
tatum_row[["player_name", "season", "games", "game_score", "production"]]"""
))

cells.append(nbf.v4.new_markdown_cell(
    "Notice how `production` = `game_score` \u00d7 `games`.  "
    "Tatum played only 16 games in 2025-26 (the season was still in progress "
    "when this data was captured), so his production is lower than in full seasons."
))

# ---------------------------------------------------------------------------
# Section 4: Production per $1M for one player
# ---------------------------------------------------------------------------
cells.append(nbf.v4.new_markdown_cell(
    "## 4. Production per $1M for one player\n\n"
    "The app\u2019s headline metric is **production per $1M of salary**.  "
    "It answers: *for every million dollars we paid this player, "
    "how many units of Game Score production did we get?*\n\n"
    "Think of it like a return ratio: if a stock costs $1 and pays "
    "$5 in dividends, the return is 5\u00d7.  Here the \"cost\" is salary "
    "in millions, and the \"return\" is season production."
))
cells.append(nbf.v4.new_code_cell(
    """# One player's per-$1M: production / (salary / 1,000,000)
salary = row["cash_salary"]
production = float(tatum_row[tatum_row["season"] == row["season"]]["production"].iloc[0])
per_1m = production / (salary / 1_000_000)
print(f"Player: Jayson Tatum ({row['season']})")
print(f"  Season production: {production:,.1f}")
print(f"  Cash salary:       ${salary:,.0f}")
print(f"  Per $1M:           {per_1m:,.1f}")"""
))

cells.append(nbf.v4.new_markdown_cell(
    "So for every million dollars of Tatum\u2019s salary, the Celtics got "
    "a return equal to his production divided by salary in millions.  "
    "A different player with the same production but half the salary "
    "would deliver twice as much per $1M."
))

# ---------------------------------------------------------------------------
# Section 5: The Chief's page-5 example
# ---------------------------------------------------------------------------
cells.append(nbf.v4.new_markdown_cell(
    "## 5. The Chief\u2019s page-5 example: why we divide totals, not average ratios\n\n"
    "The Chief worked out a key insight on page 5 of his notes: "
    "when combining players, **you divide the sum of production by "
    "the sum of salary** \u2014 you do **not** average the individual "
    "per-$1M numbers.\n\n"
    "His example:\n\n"
    "| Player | Season production | Salary | Production per $1M |\n"
    "|---|---|---|---|\n"
    "| A | 100 | $1M | 100.0 |\n"
    "| B | 200 | $10M | 20.0 |\n"
    "| **Together** | **300** | **$11M** | **27.3** |\n\n"
    "The average of 100 and 20 is **60** \u2014 but the real combined "
    "ratio is **27.3**.  Why?  Because Player B makes ten times "
    "as much money, so his lower efficiency drags the blended rate "
    "down.  This is a **salary-weighted average**, exactly like a "
    "portfolio return: if one big holding performs poorly, it "
    "pulls down the overall return."
))
cells.append(nbf.v4.new_code_cell(
    """# Reproduce the Chief's example with a tiny hand-made DataFrame
chief_example = pd.DataFrame({
    "player": ["A", "B"],
    "production": [100.0, 200.0],
    "salary": [1_000_000, 10_000_000],
})
chief_example["per_1m_each"] = chief_example["production"] / (chief_example["salary"] / 1_000_000)
chief_example"""
))

cells.append(nbf.v4.new_code_cell(
    """# "Divide the totals" approach (the correct one)
total_prod = chief_example["production"].sum()
total_sal = chief_example["salary"].sum()
combined = total_prod / (total_sal / 1_000_000)
print(f"Sum production: {total_prod}")
print(f"Sum salary:     ${total_sal:,.0f}")
print(f"Combined per $1M: {combined:.1f}")
print(f"Naive average of 100 and 20: {(100 + 20) / 2:.1f}")"""
))

cells.append(nbf.v4.new_markdown_cell(
    "The **combined** ratio is 27.3, not 60.  "
    "Player B\u2019s $10M salary weighs his 20.0 ratio much more heavily "
    "than Player A\u2019s $1M weighs his 100.0.\n\n"
    "Now let us confirm that the app\u2019s `per_million` function gives "
    "the same result."
))
cells.append(nbf.v4.new_code_cell(
    """from salaries_terminal.metrics import per_million
app_result = per_million(total_prod, total_sal)
print(f"per_million({total_prod}, {total_sal}) = {app_result:.1f}")"""
))

cells.append(nbf.v4.new_markdown_cell(
    "Same answer.  This is the function the app uses everywhere: "
    "it never averages the per-$1M ratios of individual players."
))

# ---------------------------------------------------------------------------
# Section 6: Percent of team
# ---------------------------------------------------------------------------
cells.append(nbf.v4.new_markdown_cell(
    "## 6. Percent of team\n\n"
    "Sometimes we want to know: *what share of the team\u2019s total "
    "production came from this group of players?*  That is simply:"
    "\n\n`100 \u00d7 node production / team production`\n\n"
    "Both numbers use only rows that have a salary (no salary = "
    "not counted).  Let us see Tatum\u2019s share of the Celtics\u2019 "
    "2025-26 production."
))
cells.append(nbf.v4.new_code_cell(
    """# Compute team production for 2025-26
team_prod = pts_scored[
    (pts_scored["team_id"] == "BOS") &
    (pts_scored["season"] == "2025-26") &
    pts_scored["has_salary"]
]["production"].sum()
# Tatum's share
tatum_prod = float(tatum_row[
    (tatum_row["season"] == "2025-26") & tatum_row["has_salary"]
]["production"].iloc[0])
pct = 100.0 * tatum_prod / team_prod
print(f"2025-26 Celtics total (salaried): {team_prod:,.1f}")
print(f"Jayson Tatum:                     {tatum_prod:,.1f}")
print(f"Tatum's share:                    {pct:.2f}%")"""
))

cells.append(nbf.v4.new_markdown_cell(
    "The output shows Tatum\u2019s share of the Celtics\u2019 salaried "
    "production in 2025-26.  "
    "Check the app\u2019s `percent_of` function gives the same answer."
))
cells.append(nbf.v4.new_code_cell(
    """from salaries_terminal.metrics import percent_of
print(f"percent_of({tatum_prod:.1f}, {team_prod:.1f}) = {percent_of(tatum_prod, team_prod):.2f}")"""
))

# ---------------------------------------------------------------------------
# Section 7: Known issues
# ---------------------------------------------------------------------------
cells.append(nbf.v4.new_markdown_cell(
    "## 7. Known issues (left for later)\n\n"
    "Two quirks are visible in real data and are deliberately "
    "not fixed in v0.0.1.  The Chief will address them in a "
    "future version."
))
cells.append(nbf.v4.new_markdown_cell(
    "### 7a. Negative Game Scores\n\n"
    "Game Score can be negative \u2014 a player who shoots poorly, "
    "turns the ball over often, and fouls a lot can end up with "
    "a negative score.  Let us count how many rows in the "
    "database are negative."
))
cells.append(nbf.v4.new_code_cell(
    """# Count negative Game Scores across all regular-season rows
all_scored = add_game_score(tables["pts"].copy())
all_scored = all_scored.merge(tables["player"], on="player_id", how="left")
neg = all_scored[all_scored["game_score"] < 0]
print(f"Total regular-season rows: {len(all_scored)}")
print(f"Rows with negative Game Score: {len(neg)}")
print(f"Minimum Game Score: {neg['game_score'].min():.3f}")
print()
print("A few examples:")
neg[["player_name", "season", "team_id", "game_score"]].head(3)"""
))

cells.append(nbf.v4.new_markdown_cell(
    "A few hundred rows are negative.  When a group\u2019s only "
    "salaried rows are negative, the group\u2019s total is negative too.  "
    "The app shows negative values as-is with a dashed red edge.  "
    "No floor or cap is applied in v0.0.1."
))
cells.append(nbf.v4.new_markdown_cell(
    "### 7b. Tiny salaries blow up the per-$1M ratio\n\n"
    "A rookie on a minimum contract earns a very small salary "
    "(the lowest in the data is around $4,600 per season).  "
    "If that player has even a modest Game Score, dividing by "
    "a tiny salary in millions produces a huge number.\n\n"
    "The most extreme example in the Celtics\u2019 default view is "
    "the **SEC** draft child \u2014 a player drafted from the SEC "
    "who makes about $62,000."
))
cells.append(nbf.v4.new_code_cell(
    """from salaries_terminal.flows import compute_flow_view
view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
# Find the SEC child under the Draft group
for g in view["inflow"]:
    if g["label"] == "Draft":
        for c in g["children"]:
            if c["label"] == "SEC":
                sec = c
                break
print(f"SEC child:")
print(f"  Per $1M:       {sec['per_1m']:.1f}")
print(f"  Production:    {sec['production']:.1f}")
print(f"  Salary:        ${sec['salary']:,.0f}")
print(f"  Players:       {sec['players']}")
print(f"  % of team:     {sec['pct']:.3f}%")"""
))

cells.append(nbf.v4.new_markdown_cell(
    "Over **619 per $1M** on a salary of about $62,000.  "
    "That number is technically correct (the ratio is right), "
    "but it dominates every comparison: no other group can "
    "compete with a 619\u00d7 return.  This is a known distortion.\n\n"
    "**Both issues** \u2014 negative scores and tiny salaries \u2014 are "
    "accepted for v0.0.1.  The app does not filter, floor, or "
    "cap anything.  The Chief will address them in a later "
    "version, likely by setting a minimum salary threshold "
    "or by capping the ratio."
))

# ---------------------------------------------------------------------------
# Section 8: Reading per $1M
# ---------------------------------------------------------------------------
cells.append(nbf.v4.new_markdown_cell(
    "## 8. Reading per $1M: a return on that slice of payroll\n\n"
    "A group\u2019s per $1M number tells us what each million dollars "
    "of salary in that group delivered in production.  Think of it like "
    "a rate of return on every million you invested.\n\n"
    "**Above the team rate = a higher return on that slice of payroll.**  "
    "When a group\u2019s per $1M is higher than the team\u2019s overall "
    "per $1M, every dollar you spent in that group bought more output "
    "than the team\u2019s average dollar did.  You got a better deal there.\n\n"
    "**Below the team rate** isn\u2019t automatically bad.  "
    "Stars are paid for scarcity: a max-contract player costs a lot "
    "but is hard to replace.  The question is whether the lower return "
    "is justified by what the player does that the numbers don\u2019t "
    "capture \u2014 leadership, playoff experience, drawing fans."
))
cells.append(nbf.v4.new_code_cell(
    '# For BOS default view: each inflow group per_1m, team rate, and ratio\n'
    "view = compute_flow_view(load_tables(), \"BOS\", \"2023-24\", \"2025-26\", True, \"For team\")\n"
    'team_pm = view["team"]["per_1m"]\n'
    'print(f"Team per $1M: {team_pm:.2f}\\n")\n'
    'print(f"{\'Group\':15s}  {\'Per $1M\':>9s}  {\'Ratio\':>6s}")\n'
    'print("-" * 35)\n'
    'for g in view["inflow"]:\n'
    '    if g["per_1m"] is not None:\n'
    '        ratio = g["per_1m"] / team_pm\n'
    '        print(f\"{g[\'label\']:15s}  {g[\'per_1m\']:9.2f}  {ratio:6.1f}\")\n'
    '    else:\n'
    '        print(f\"{g[\'label\']:15s}  {\'None\':>9s}  {\'N/A\':>6s}\")'
))
cells.append(nbf.v4.new_markdown_cell(
    "Reading the output above:\n\n"
    "* **Free Agency** at 3.6\u00d7 the team rate means cheap signings "
    "punched well above their cost.  Free agents the Celtics picked up "
    "for small salaries delivered far more per dollar than the team average.\n\n"
    "* **Draft** and **NBA** below the team rate means those groups "
    "cost more per unit of output \u2014 max contracts and high draft "
    "picks are priced for scarcity, not efficiency.\n\n"
    "* **Else** above the team rate includes special cases like "
    "comebacks and expansion-draft acquisitions, which often come "
    "at below-market salaries."
))
cells.append(nbf.v4.new_markdown_cell(
    "### The $500K guard: why tiny salaries make the ratio meaningless\n\n"
    "A rookie on a minimum contract earns about $4,600 per season.  "
    "If that rookie has even a modest Game Score, his per $1M number "
    "can be 600\u00d7 or more \u2014 a number that dominates every "
    "comparison and makes the rest of the map unreadable.\n\n"
    "v0.0.4b introduces a **$500K salary floor**.  Groups whose total "
    "salary is below $500K are hidden when the per $1M switch is on.  "
    "They aren\u2019t lost \u2014 they return when you turn the switch "
    "off.  The point is: at tiny salary levels the ratio is not "
    "meaningful; you need enough salary mass for the per-dollar "
    "comparison to make sense.\n\n"
    "Empty groups (a group with no rows at all) are simply not drawn.  "
    "The map shows only groups that have data."
))

# ---------------------------------------------------------------------------
# Write
# ---------------------------------------------------------------------------
nb.cells = cells
nbf.write(nb, "notebooks/02_game_score_and_production.ipynb")
print("Written notebooks/02_game_score_and_production.ipynb")