# SPEC v0.0.1: Salaries Analytics Terminal (pilot)

**What this file is:** the single source of truth for **what** to build. The phase files say **who builds what, in what order**. If a phase file and this SPEC disagree, this SPEC wins. If this SPEC is silent or ambiguous, **stop and ask the Chief of Design**. Do not invent a rule.

**Decided by:** the Chief of Design, 2026-11-21, through a Q&A with the technical project manager. Background: `docs/reference/handwritten_notes_transcription.md` (the sketch, typed out) and `docs/reference/NBA_schema_current_2026-10-17.md` (every table and column).

---

## 1. What the app is, in one paragraph

A one-screen, localhost-only Dash web app. It draws an **SPLC-style flow map** (like Bloomberg's supply-chain chart) for **one NBA team** over a **window of seasons**.

- **Left side (inflows):** where the team's players came from (Draft, other NBA teams, Free Agency, Else).
- **Right side (outflows):** where departing players went (Free Agency, other NBA teams, Else).
- **Every number** is **Game Score production per $1M of salary**, or, in "% of team" mode, the share of the team's production.

Clicking a group node expands it into its children (teams, or college conferences). A magnifier focuses on one expanded group. The nodes drift gently so the page feels alive.

v0.0.1 is a **pilot**. Keep everything simple, readable and correct. Nothing beyond this file.

---

## 2. Hard rules

1. **`uv` only.** Never run `python`, `pip`, `jupyter` or `pytest` directly. Always use `uv run ...`, `uv add ...`, `uv sync`.
   - The project already pins `dash==4.5.1`, `dash-cytoscape==1.0.2`, `dash-mantine-components==3.0.0`, `plotly[express]==7.1.0`. **Do not change these pins.**
2. **Localhost only.** No deployment config, no Plotly Cloud, no Docker, no auth.
3. **The database is read-only.** `db/nba.duckdb`. Always open it with `duckdb.connect(path, read_only=True)`, load what you need into pandas, and close the connection. Never write to it, never copy it, never create tables in it. (The user calls it "nba.db"; the real file is `db/nba.duckdb`.)
4. **Game Score only.** No other stat, no raw-points mode, no other metric.
5. **Regular season only.** `season_type = 'regular'`. Playoff rows have no salary.
6. **No hover tooltips, no side-panel or under-panel content, no phone layout.** Desktop only (design at 1440×900 and check at 1280×800).
7. **Windows machine.** If printing DataFrames or Unicode to the terminal crashes with `UnicodeEncodeError: 'charmap'`, set `PYTHONIOENCODING=utf-8` for that command. Don't "fix" the data.
8. **DuckDB 2.x API.** Use `con.execute(sql, params).df()` or `.fetchall()`. Relation objects no longer have `.fetchone()`.
9. **DuckDB DECIMAL columns may arrive in pandas as Python `Decimal` objects** (depending on the duckdb version; 2.0.1 gives floats). Always cast every stat column used in math with `.astype(float)`, so it works either way.
10. **Use the skill.** `.kilo/skills/build-dash-apps-reliably/SKILL.md`. Before using any component property not already written in this SPEC, run:
    `uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py lookup <module.Component> <property>`

---

## 3. Files and folders (final shape of the project)

```
CapstoneProjPt2/
  app.py                      # creates `app` (Dash) at module level; `uv run app.py` starts it at http://127.0.0.1:8050
  main.py                     # replaced with 3 lines that import and run app.app (so `uv run main.py` also works)
  salaries_terminal/
    __init__.py
    config.py                 # paths, defaults, constants, colors (section 4)
    data.py                   # read-only DuckDB load -> pandas (section 5)
    metrics.py                # Game Score, production, per $1M, percent (section 6)
    flows.py                  # inflow/outflow grouping + totals -> plain dict "FlowView" (sections 7-8)
    elements.py               # FlowView + UI state -> Cytoscape elements list (section 10)
    styles.py                 # Cytoscape stylesheet (section 11)
    layout.py                 # the page: Mantine components (section 9)
    callbacks.py              # all Dash callbacks (section 12)
  assets/
    style.css                 # small page CSS (section 9)
    float.js                  # the gentle node drift (section 13)
  notebooks/
    01_database_tour.ipynb
    02_game_score_and_production.ipynb
    03_inflows_and_outflows.ipynb
    04_how_dash_draws_the_map.ipynb
  tests/
    test_flows.py             # golden numbers (section 14)
    test_elements.py          # structure checks (section 14)
  dev/
    float_demo.py             # tiny standalone app used to build float.js (Phase 1)
  docs/
    reference/                # the Chief's notes, sketch, schema (already there)
    BUILD_LOG.md              # every phase appends what it did, commands run, problems
  instructions/               # these files
  db/nba.duckdb               # existing, read-only
```

**Dependencies to add (Phase 0):**
- `uv add duckdb pandas`
- `uv add --dev pytest ipykernel nbconvert`

Nothing else without asking.

---

## 4. Constants (`config.py`)

| Name | Value |
|---|---|
| `PROJECT_ROOT` | `Path(__file__).resolve().parent.parent` |
| `DB_PATH` | `PROJECT_ROOT / "db" / "nba.duckdb"` |
| `APP_TITLE` | `"Salaries Analytics Terminal"` |
| `DEFAULT_TEAM` | `"BOS"` (Boston Celtics) |
| `DEFAULT_START` | `"2023-24"` |
| `DEFAULT_END` | `"2025-26"` |
| `TOP_N_CHILDREN` | `6` (show the 6 biggest children, merge the rest into one "Other (k)" node) |
| `MODE_PER` / `MODE_PCT` | `"Per $1M"` / `"% of team"` (these exact strings are the SegmentedControl values) |
| `OUT_FOR_TEAM` / `OUT_FOR_NEXT` | `"For team"` / `"For next team"` |
| `GAME_SCORE_WEIGHTS` | the dict in section 6 |

Seasons are text like `"2023-24"`. Comparing them as strings sorts correctly (`"2023-24" < "2025-26"`).

---

## 5. Loading data (`data.py`)

One function, `load_tables() -> dict[str, pd.DataFrame]`, cached with `functools.lru_cache(maxsize=1)`. It is called once at app start-up. The data is small: about 17k rows.

| Key | Query |
|---|---|
| `"pts"` | `SELECT * FROM player_teamseason WHERE season_type = 'regular'` |
| `"stay"` | `SELECT * FROM stay` |
| `"team"` | `SELECT team_id, node_id, team_fullname FROM team` |
| `"player"` | `SELECT player_id, player_name, college_id FROM player` |
| `"college"` | `SELECT college_id, college_conf FROM college` |
| `"season"` | `SELECT season FROM season ORDER BY season` |

- Cast the 11 stat columns used by Game Score (section 6) and `games` to `float`, and `cash_salary` to `float`. Missing salary stays `NaN`.
- Close the connection in a `finally:` block.

**What a row is (read this before touching flows):**
- **`player_teamseason` (pts):** one player × one team × one season (regular season here). Mid-season movers have one row per team. `games` = games for that team. Stats are **per-game averages**. `cash_salary` = what that team paid him that season (may be empty).
- **`stay`:** one unbroken stretch of one player with one team. It holds how he **arrived** (`arrival_route`, `arrival_from`) and how he **left** (`departure_route`, `departure_to`). Each pts row points to its stay with `stay_id`. A stay has no player or team column; get both through its pts rows.
- **`arrival_from` / `departure_to`** are **NODE ids**, not team codes. Map them to team codes with `team.node_id → team.team_id`. (The `other_league` table is empty, so every non-null node id here is a team.)

**Route values actually in the data:**
- `arrival_route`: `free_agency`, `trade`, `draft`, `waiver_claim`, `expansion_draft`, or NULL (a comeback from retirement).
- `departure_route`: `trade`, `free_agency`, `waived`, `retirement`, or NULL (stay still open = still on the roster).
- `other_league` is a legal value in both columns but appears 0 times. Handle it anyway (section 7).

---

## 6. The metric (`metrics.py`)

**Game Score** (Hollinger), per row, from per-game averages:

```python
GAME_SCORE_WEIGHTS = {
    "avg_pts": 1.0, "field_goals": 0.4, "fg_att": -0.7,
    "fre_att": -0.4, "free_thr": 0.4,          # -0.4 * (fre_att - free_thr)
    "off_rb": 0.7, "def_rb": 0.3, "stls": 1.0, "asts": 0.7,
    "blks": 0.7, "fouls": -0.4, "tnvs": -1.0,
}
game_score = sum(weight * row[column] for column, weight in GAME_SCORE_WEIGHTS.items())
```

**Season production** of a row = `game_score × games`. This turns a per-game average back into a season amount for that team.

**Salaried row** = `cash_salary` is not null **and** `> 0`.

**Rows without salary are left out of every number**, numerator and denominator alike. There is no raw-points mode, so they simply do not count yet. The app shows a small note with how many were left out (section 9).

**Per $1M** of any set of rows (a node) = `sum(production of its salaried rows) / (sum(cash_salary of its salaried rows) / 1_000_000)`.
- This is the Chief's page-5 rule: **divide the totals**. Never average the players' individual ratios.
- If the set has no salaried rows, the value is `None` (shown as "—").

**% of team** of a node = `100 × node production / team production`. Both use salaried rows only. Team production is the team node's own production (section 8). `None` when the node has no salaried rows.

**Known, accepted issues (do not fix in v0.0.1):**
- Game Score can be negative (a few hundred rows), so a node can be negative.
- Tiny salaries (minimum in the data is $4,608) produce huge per-$1M numbers. The Chief will handle this later.
- Do not filter, floor or cap anything.

Functions to write:
- `add_game_score(pts) -> DataFrame`: returns a copy with new columns `game_score`, `production`, `has_salary`.
- `per_million(production_sum, salary_sum) -> float | None`
- `percent_of(part, whole) -> float | None`

---

## 7. Grouping rules (`flows.py`)

The **window** = seasons `start ≤ season ≤ end` (string comparison). The **team rows** = pts rows with `team_id = team` and season in the window, joined to their stay, the player, and the player's college.

### 7a. Inflow: every team row is credited to how the player ARRIVED for that stay

This is the "stock view": a player who arrived before the window still counts, credited to his original arrival.

**Separate free agency = ON (default):**

| Inflow group | Rows whose `arrival_route` is | Children (one per…) |
|---|---|---|
| **Draft** | `draft` | the player's college conference: `college.college_conf`. Special labels: `college_id` NULL → `"No US college"`; `college_id = 0` → `"High school"`; conference NULL → `"Unknown conference"` |
| **NBA** | `trade`, `waiver_claim` | the team he came from (`arrival_from` → team full name) |
| **Free Agency** | `free_agency` | the team he came from; `arrival_from` NULL → `"No previous team"` |
| **Else** | NULL (comeback), `expansion_draft`, `other_league` | `"Comeback"`, `"Expansion draft"`, `"Other league"` |

**Separate free agency = OFF:**

| Inflow group | Rows whose `arrival_route` is | Children |
|---|---|---|
| **Draft** | same as above | same |
| **NBA** | `trade`, `waiver_claim`, **and** `free_agency` with a non-null `arrival_from` | the team he came from, **plus a Direct/Agents split**: Direct = `trade` + `waiver_claim` rows, Agents = `free_agency` rows |
| **Else** | NULL, `expansion_draft`, `other_league`, **and** `free_agency` with NULL `arrival_from` | adds `"Undrafted free agent"` |

There is no Free Agency node when the box is off.

### 7b. Outflow: stays that ENDED inside the window

A stay of this team **departed in the window** when:
- `departure_route` is **not** NULL, **and**
- the stay's **last regular season** (the max `season` over **all** of that stay's pts rows, not just those in the window) is inside the window.

Players still on the roster (open stay, `departure_route` NULL) are **never** on the outflow side. They only count in the team total.

**Separate free agency = ON:**

| Outflow group | `departure_route` | Children |
|---|---|---|
| **Free Agency** | `free_agency` | the team he went to (`departure_to`) |
| **NBA** | `trade`; `waived` **with** a non-null `departure_to` | the team he went to |
| **Else** | `retirement`; `waived` with NULL `departure_to`; `other_league` | `"Retired"`, `"Waived, unclaimed"`, `"Other league"` |

**Separate free agency = OFF:** NBA also takes `free_agency`, and its children get a Direct/Agents split (Direct = `trade` + `waived` → team, Agents = `free_agency`). No Free Agency node.

### 7c. Outflow value: "For team" vs "For next team" (a control on screen)

- **For team (default):** the departed stay's own team rows **inside the window**. This is the production the player gave **this** team before leaving: value that walked out the door.
- **For next team:** the production he gave his **next** team, inside the window.
  - Next stay = the same player's stay at the `departure_to` team with the earliest first season that is `≥` the departed stay's last season. "First season" = min `season` over that stay's pts rows. Use `≥`, not `>`, because a mid-season trade puts both teams in the same season.
  - Use that next stay's pts rows **inside the window**, with that team's salary.
  - If `departure_to` is NULL (retired, unclaimed waiver), or no such stay exists, or none of its rows fall in the window: this departure contributes nothing.
  - Else-group children will therefore usually be "—" in this mode. That is correct.
- **"% of team" in For-next-team mode** still divides by **this** team's production. So outflow percentages can add up to anything. Accepted for v0.0.1.

### 7d. Children list: top 6 + Other

- Within a group, sort the children by **production** (largest first). Use production, not per $1M, so tiny samples don't jump to the top.
- Keep the first `TOP_N_CHILDREN` (6).
- If there are more, merge the rest into one child labelled `"Other (k)"`, where k = how many were merged. Its numbers are computed from the merged rows' totals (sum production, sum salary, then divide). Never average the children's ratios.
- Children with no salaried rows sort last and show "—".

### 7e. Groups are always present

Every group listed for the current checkbox state is always in the FlowView, even with zero rows. It is then drawn as an empty node with "—". (Example: the Celtics' default window has no inflow "Else" rows when the checkbox is on.)

---

## 8. The FlowView (output of `flows.compute_flow_view`)

```python
compute_flow_view(tables, team_id: str, start: str, end: str,
                  separate_fa: bool, outflow_basis: str) -> dict
```

It returns **plain JSON-serializable dicts, lists, str, int, float and None only**, with no numpy types. That way it can go into a `dcc.Store` and be printed in notebooks.

```python
{
  "team": {"team_id": "BOS", "name": "Boston Celtics",
           "production": 24340.13, "salary": 578681648.0, "per_1m": 42.061, "pct": None,
           "players": ..., "rows": 54, "excluded_no_salary": 4},
  "params": {"start": "2023-24", "end": "2025-26", "separate_fa": True, "outflow_basis": "For team"},
  "inflow":  [  # in this display order: Draft, NBA, Free Agency (only if separate_fa), Else
     {"key": "in:Draft", "label": "Draft", "production": ..., "salary": ..., "per_1m": ..., "pct": ...,
      "players": ..., "rows": ...,
      "children": [
         {"key": "in:Draft:ACC", "label": "ACC", "production": ..., "salary": ..., "per_1m": ..., "pct": ...,
          "players": ..., "rows": ...,
          "direct": None, "agents": None},   # Direct/Agents only on NBA children when separate_fa is False:
      ]},                                     #   then each is {"production","salary","per_1m","pct"}
     ...],
  "outflow": [ ... same shape; display order: Free Agency (only if separate_fa), NBA, Else ... ]
}
```

- `players` = distinct `player_id` among salaried rows.
- `rows` = number of salaried rows.
- `excluded_no_salary` (team only) = the team's window rows without salary.
- Keys must be stable and unique: `"in:<Group>"`, `"in:<Group>:<child label>"`, `"out:<Group>"`, `"out:<Group>:<child label>"`.

---

## 9. The page (`layout.py`, `assets/style.css`)

**Style: basic, minimalist, typical light analytics.** White panels on a very light grey page, thin borders, soft pastel node colors, no shadows heavier than Mantine's `shadow="xs"`, Mantine's default font.

**Layout:** one fixed screen (`height: 100vh`, no page scroll), 12px gaps and padding.

```
+------------------------------------------------------------------------------------+
| Salaries Analytics Terminal                                                        |  <- dmc.Title order=3
+------------------------------------------------------------+-----------------------+
| MAIN PANEL (dmc.Paper, withBorder)                         | SIDE PANEL            |
| [Team v][Metric v][Mode: Per $1M | % of team]              | (dmc.Paper, withBorder|
| [Season start v][Season end v][Outflow: For team | For next]  id="side-panel",   |
| [x] Separate free agency      "4 player-seasons left out (no salary)"  (small, dimmed)|  EMPTY)   |
| [Back to full map] (only visible in focus mode)            |                       |
|                                                            |                       |
|             <<< Cytoscape map fills the rest >>>           |                       |
+------------------------------------------------------------+                       |
| UNDER PANEL (dmc.Paper, withBorder, id="under-panel", EMPTY)|                      |
+------------------------------------------------------------+-----------------------+
```

- Width split: left column (main + under) **70%**, side panel **30%**.
- Height split in the left column: main panel **70%**, under panel **30%**.
- Use flexbox (`dmc.Flex` / `dmc.Stack` or plain `html.Div` with style). Every flex child that must shrink needs `minHeight: 0`.
- The map container must get a real height. Give the Cytoscape `style={"width": "100%", "height": "100%"}` inside a parent with `flex: 1; min-height: 0`. If it renders blank, see the skill's diagnostics ("Graph area is blank").
- **The side and under panels are truly empty:** the bordered box only, no text, no title, no callbacks.

**Controls** (inside the main panel, at the top, `dmc.Group` rows, `size="sm"` everywhere):

| id | Component | Settings |
|---|---|---|
| `team-select` | `dmc.Select` | label "Team"; data = the 30 teams as `{"value": team_id, "label": team_fullname}` sorted by name; value `"BOS"`; `searchable=True`; `allowDeselect=False` |
| `metric-select` | `dmc.Select` | label "Metric"; data `[{"value": "game_score", "label": "Game Score per $1M"}]`; value `"game_score"`; `allowDeselect=False` |
| `mode-control` | `dmc.SegmentedControl` | data `["Per $1M", "% of team"]`; value `"Per $1M"` (put a small `dmc.Text` "Mode" label before it) |
| `season-start` | `dmc.Select` | label "Season start"; data = all seasons from the `season` table; value `"2023-24"`; `allowDeselect=False` |
| `season-end` | `dmc.Select` | label "Season end"; same data; value `"2025-26"`; `allowDeselect=False` |
| `outflow-basis` | `dmc.SegmentedControl` | data `["For team", "For next team"]`; value `"For team"` (small "Outflow" label before it) |
| `separate-fa` | `dmc.Checkbox` | label "Separate free agency"; `checked=True` |
| `excluded-note` | `dmc.Text` | `size="xs"`, `c="dimmed"`; text like `"4 player-seasons left out (no salary)"`; empty string when 0 |
| `back-button` | `dmc.Button` | `"← Back to full map"`, `variant="light"`, `size="xs"`; hidden unless in focus mode |
| `flow-map` | `cyto.Cytoscape` | see section 10 |
| `flow-view` | `dcc.Store` | holds the FlowView dict |
| `ui-state` | `dcc.Store` | holds `{"expanded": None, "focus": None}` |

**Invalid window** (start after end): set `error="Start must be on or before end"` on both season selects. Keep the map unchanged (`dash.no_update`). Clear the errors when the window is valid again.

**DMC 3 set-up (mandatory, or the page is blank):** call `_dash_renderer._set_react_version("19.2.4")` **before** `Dash(...)`, and wrap the whole layout in `dmc.MantineProvider`. Copy the pattern from `.kilo/skills/build-dash-apps-reliably/assets/network_app.py`.

---

## 10. The map (`elements.py`)

```python
build_elements(view: dict, mode: str, ui_state: dict) -> list[dict]
```

This is a **pure function**: no Dash imports, easy to test and to show in notebook 04.

**Cytoscape component settings** (all verified in the pinned version):
- `layout={"name": "preset", "fit": True, "padding": 30}`
- `autoungrabify=True` (nodes can't be dragged)
- `userZoomingEnabled=False`, `userPanningEnabled=False`, `boxSelectionEnabled=False`
- `responsive=True`

The camera fits whatever is on screen. That is how "zoom" works in focus mode: fewer elements means a closer fit.

**Positions** (preset; x grows to the right, y grows downward):

| Element | x | y |
|---|---|---|
| Team node | 0 | 0 |
| Inflow groups | −320 | stacked, 120 apart, centered on 0, in display order |
| Outflow groups | +320 | stacked, 120 apart, centered on 0 |
| Children of the expanded inflow group | −640 | stacked, 90 apart, centered on 0 |
| Children of the expanded outflow group | +640 | stacked, 90 apart, centered on 0 |
| Magnifier node of the expanded group | group.x − 105 (inflow) / group.x + 105 (outflow) | group.y − 42 |

"Stacked, centered on 0" for n items with gap g: `y_i = (i − (n − 1) / 2) × g`.

**Every node's `data` also carries `hx` and `hy`** = its x and y. `float.js` uses them as the "home" position (section 13).

**Node ids:** use the FlowView keys (`in:NBA`, `in:NBA:San Antonio Spurs`), `"team"`, `"mag:<group key>"`, `"ghost"`.

**Node data fields:** `id`, `label`, `kind` (`team` / `group` / `child` / `magnifier` / `ghost`), `side` (`in` / `out` / `center`), `group` (`Draft` / `NBA` / `Free Agency` / `Else`), `hx`, `hy`.

**Node classes** (space-separated string): the kind, plus a color class (`c-team`, `c-draft`, `c-nba`, `c-fa`, `c-else`), plus `empty` when the value is None, plus `negative` when the value is < 0.

**Labels** (multi-line with `\n`):

| Node | Mode "Per $1M" | Mode "% of team" |
|---|---|---|
| Team | `Boston Celtics\n42.1 per $1M` | **same**: the team never shows a percentage |
| Group / child | `NBA\n33.5 per $1M` | `NBA\n35.6%` |
| Child, separate FA off (NBA only) | `San Antonio Spurs\n48.3 per $1M\nDirect 40.1 · Agents 61.0` | `San Antonio Spurs\n12.9%\nDirect 9.0% · Agents 3.9%` |
| No data | `Else\n—` | `Else\n—` |

(The Direct/Agents numbers in this table are made-up examples of the format; the team and group numbers are real.)
Formats: per $1M **one decimal**; percent **one decimal + %**; thousands separator if ≥ 1,000 (`1,234.5`). A missing Direct or Agents part shows "—".

**Edges:**
- Inflow: group → team; child → its group.
- Outflow: team → group; group → child.
- Arrow on the target end.
- Edge `data`: `id` (`"e:<source>-><target>"`), `source`, `target`, `width`.
- `width = 2 + 10 × |value| / max|value|`, where max is taken over the edges of the **same tier** currently drawn (all group edges together; the expanded group's child edges together).
- Value None → width 1 and class `empty` (dotted). Value < 0 → class `negative` (dashed, soft red).

**Expand / collapse** (`ui_state["expanded"]` = a group key or None):
- Only **one** group can be expanded at a time, on either side.
- When a group is expanded, draw its children, their edges, and its magnifier node (label `"🔍"`, small circle).

**Focus mode** (`ui_state["focus"]` = a group key or None; only set while that group is expanded):
- Draw **only** the focused group, its children, their edges, and one small **ghost** node.
- The ghost sits where the team would be on that side: inflow focus → ghost at (group.x + 200, group.y); outflow focus → ghost at (group.x − 200, group.y).
- The ghost's label is `"→ <team name>"` (inflow) or `"<team name> →"` (outflow), with an edge between group and ghost in the normal direction. This is the "small thing still showing the line".
- No magnifier is drawn in focus mode.
- With `fit: True` the camera zooms onto these few nodes automatically.

---

## 11. Colors and stylesheet (`styles.py`)

Light pastels. A fill plus a slightly darker border of the same hue. Text `#343a40`.

| Class | Fill | Border |
|---|---|---|
| `c-team` | `#cfe2ff` | `#9ec5fe` |
| `c-draft` | `#d1f2e1` | `#a3e4c1` |
| `c-nba` | `#e2d9f3` | `#c5b3e6` |
| `c-fa` | `#ffe5d0` | `#fecba1` |
| `c-else` | `#e9ecef` | `#ced4da` |

| Selector | Style |
|---|---|
| Page background | `#f8f9fa` |
| Panels | white, Mantine border |
| `node` | `shape: round-rectangle`, `label: data(label)`, `text-wrap: wrap`, `text-max-width: 150px`, `text-valign: center`, `text-halign: center`, `font-size: 11px`, `color: #343a40`, `border-width: 1.5`, `width: 160`, `height: 58` |
| `.team` | `width: 200`, `height: 80`, `font-size: 13px`, `font-weight: bold` |
| `.child` | `width: 170`, `height: 50`, `font-size: 10px`, `background-opacity: 0.6` (lighter than its parent group) |
| `.magnifier` | `shape: ellipse`, `width: 30`, `height: 30`, white fill, border `#adb5bd`, `font-size: 14px` |
| `.ghost` | `width: 130`, `height: 30`, white fill, dashed border `#ced4da`, `color: #868e96`, `font-size: 10px` |
| `.empty` (node) | `color: #adb5bd` |
| `edge` | `curve-style: bezier`, `line-color: #ced4da`, `target-arrow-shape: triangle`, `target-arrow-color: #ced4da`, `width: data(width)`, `opacity: 0.9` |
| `edge.empty` | `line-style: dotted`, `width: 1` |
| `edge.negative` | `line-style: dashed`, `line-color: #f1aeb5`, `target-arrow-color: #f1aeb5` |

The colors are a starting point. The Chief may change them after the pilot, so keep them all in one dict in `config.py` or `styles.py`.

---

## 12. Callbacks (`callbacks.py`)

Three callbacks. Register them with a `register_callbacks(app)` function called from `app.py`.

1. **`update_view`** builds the numbers.
   - **Inputs:** `team-select.value`, `metric-select.value`, `season-start.value`, `season-end.value`, `separate-fa.checked`, `outflow-basis.value`.
   - **Outputs:** `flow-view.data`, `excluded-note.children`, `season-start.error`, `season-end.error`.
   - If start > end: return `no_update` for the store and the note, and the error text for both selects.
   - Otherwise call `compute_flow_view(...)` and clear the errors.
   - Runs on page load (no `prevent_initial_call`).

2. **`update_ui_state`** handles clicks.
   - **Inputs:** `flow-map.tapNode` (**not** `tapNodeData`: `tapNode` carries a `timeStamp`, so tapping the same node twice still fires), `back-button.n_clicks`, plus the same six control values as callback 1.
   - **State:** `ui-state.data`.
   - **Output:** `ui-state.data`.
   - Use `dash.ctx.triggered_id`:
     - a control changed → reset to `{"expanded": None, "focus": None}`;
     - `back-button` → `focus = None` (keep `expanded`);
     - tap on a **group** node → if it is already expanded, collapse it (`expanded = None`, `focus = None`); otherwise `expanded = that key`, `focus = None`;
     - tap on the **magnifier** → `focus = expanded`;
     - tap on the **ghost** → `focus = None`;
     - tap on the team node or a child → `no_update`.
   - Read the node from `tapNode["data"]` (`kind`, `id`). Handle `None`.

3. **`render_map`** draws.
   - **Inputs:** `flow-view.data`, `mode-control.value`, `ui-state.data`.
   - **Outputs:** `flow-map.elements`, `flow-map.layout`, `back-button.style`.
   - Calls `build_elements(...)`.
   - Returns a **fresh** layout dict each time (`{"name": "preset", "fit": True, "padding": 30}`) so the camera refits.
   - Shows the Back button only when `focus` is set (`{"display": "none"}` otherwise).
   - If `flow-view.data` is None, return an empty list.

---

## 13. The gentle float (`assets/float.js`)

**Goal:** "the page looks somewhat alive". Every node drifts slowly and slightly around its home spot. It is **not** draggable or interactive.

How it works (verified on 2026-11-21 against the pinned dash-cytoscape 1.0.2 in a throwaway prototype: the Cytoscape.js instance is reachable, `node.animate` works, `data('hx')` is readable, and taps still reach the Dash callback):

- Dash serves every file in `assets/` automatically. No Python change is needed.
- Find the Cytoscape.js instance: the element with id `flow-map` (or one of its descendant `div`s) has a property `_cyreg.cy`. Search `[root, ...root.querySelectorAll("div")]` for the first one with `_cyreg && _cyreg.cy`. Re-find it on every tick, because Dash may re-render.
- Every ~300 ms, for each node that has `data('hx')` and is not currently animating (`!node.animated()`):
  - pick a random target within **±6 px** of `(hx, hy)` (±3 px for the team node);
  - call `node.animate({position: {x, y}}, {duration: random 2500–4500 ms, easing: "ease-in-out-sine"})`.
- If a node is more than 20 px from home (e.g. right after Dash moved it), call `node.stop(true)` and `node.position({x: hx, y: hy})` before animating again.
- If the user's OS asks for reduced motion (`window.matchMedia("(prefers-reduced-motion: reduce)").matches`), do nothing.
- Wrap everything in `try/catch`. The float must never break the page or throw console errors. If the instance isn't there yet, just try again next tick.
- No libraries. Plain JavaScript, about 50 lines, with comments.

---

## 14. Tests and golden numbers (keep it light)

**`tests/test_flows.py`.** Default view: team BOS, 2023-24 → 2025-26, separate FA = ON, outflow = "For team". Assert within **±0.01**. (These were computed independently by the project manager on 2026-11-21 from `db/nba.duckdb` with the rules above.)

| Node | per $1M | % of team |
|---|---|---|
| Team BOS | 42.061 | (n/a) |
| `excluded_no_salary` | 4 | |
| In: Draft | 36.968 | 42.804 |
| In: NBA | 33.497 | 35.619 |
| In: Free Agency | 138.090 | 21.577 |
| In: Else | None (no rows) | None |
| In: NBA child San Antonio Spurs | 48.342 | 12.925 |
| In: NBA child "Other (4)" (Chicago, Philadelphia, Orlando, Utah) | 17.533 | 1.020 |
| In: Draft child ACC | 26.782 | 28.152 |
| In: Draft child SEC | 619.385 | 0.158 |
| Out: NBA | 25.380 | 31.129 |
| Out: Free Agency | 70.079 | 10.915 |
| Out: Else | 44.134 | 0.219 |

**Separate FA = OFF**, otherwise the default view:

| Node | per $1M | % of team |
|---|---|---|
| In: NBA | 43.551 | 50.590 |
| In: Else | 113.911 | 6.606 |
| Out: NBA | 30.417 | 42.044 |

**Outflow "For next team"**, separate FA = ON: Out NBA **28.738**, Out Free Agency **67.752**, Out Else **None**.
**Outflow "For next team"**, separate FA = OFF: Out NBA **39.019**.

Also assert that the inflow `% of team` values add to 100 (±0.05) for both checkbox states.

**If a golden number does not match:** do **not** tweak code until the number matches. Find which rule in sections 6–7 the code follows differently, and report it to the Senior Engineer. If the code follows the SPEC exactly and the number still differs, report to the Chief.

**`tests/test_elements.py`** (structure only, about 5 tests):
- node ids are unique;
- every edge's source and target exist;
- expanding `in:NBA` adds 7 child nodes (6 + Other) and 1 magnifier;
- focus on `in:NBA` leaves only that group, its children and a ghost (no team node);
- in "% of team" mode the team label contains "per $1M" and no "%".

**Plus** the skill's `check-app` and one browser click-through (Phase 5). **That is all the testing.** No coverage targets, no UI automation suites.

---

## 15. Out of scope for v0.0.1 (don't build)

- Player lists, the "why did this team get credit" view, trends, team comparisons, documentation pages.
- Anything in the side or under panel.
- Tooltips.
- Any stat besides Game Score; playoffs.
- Fixes for tiny salaries.
- Other leagues (no data yet).
- Deployment, logins.
- Phone layout.
