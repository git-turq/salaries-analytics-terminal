# Phase 4: Explanatory notebooks for the Chief (4 parallel writers + Senior review)

**Needs:** Phase 3 done. The notebooks import the real app code, so it must be final.

**Produces:** four `.ipynb` files in `notebooks/`, **executed with outputs saved**, so the Chief can read them in VS Code or on GitHub without running anything. Together they explain:
- what data comes out of the database;
- how it is manipulated, step by step;
- exactly what is handed to Dash;
- how Dash turns it into the screen.

```
 Senior: prep ──┬── Junior N1: 01_database_tour ──────────────┐
                ├── Junior N2: 02_game_score_and_production ───┤
                ├── Junior N3: 03_inflows_and_outflows ────────┼── Senior: review all 4, re-execute, commit, report
                └── Junior N4: 04_how_dash_draws_the_map ──────┘
```

## The reader (put this in every brief)

> **Who reads these:** the Chief of Design. MIS major, minors in Finance and Statistics. Comfortable with spreadsheets, basic SQL ideas, averages and weighted averages, and "return per dollar" thinking. **Has never used Dash.** Has read only a little pandas.
>
> **How to write:**
> - Every code cell is **short** (under ~15 lines) and has a markdown cell **before** it saying, in plain English, what it does and why. After any output that matters, add one more markdown sentence saying what to notice.
> - Explain each pandas operation the first time it appears, with a spreadsheet analogy:
>   - `merge` = VLOOKUP / joining two tables on a key;
>   - `groupby().sum()` = a pivot table;
>   - boolean filtering = a filter on a column.
> - Use finance analogies where they fit: per $1M = output per dollar invested, like a return ratio. Dividing totals (not averaging ratios) = a **weighted** average, weighted by salary.
> - Show **real rows** (`.head()`, small tables), never giant dumps. Round displayed numbers to 1–3 decimals.
> - Use the app's real functions (`from salaries_terminal.flows import ...`), so the notebook shows the code the app actually runs. Where a step is hidden inside a function, re-do it by hand in the notebook first, then show that the function gives the same answer. That is the "nothing is magic" rule.
> - No new packages. Plots are optional. If you add one, use `plotly.express`, which is already installed.

## How to build a notebook reliably (all writers)

Writing raw `.ipynb` JSON by hand is error-prone. Instead, **generate** it with a small script you own, `dev/make_notebook_0N.py`, using `nbformat` (installed with nbconvert):

```python
import nbformat as nbf
nb = nbf.v4.new_notebook()
nb.cells = [
    nbf.v4.new_markdown_cell("# 02 · Game Score and production per $1M\n..."),
    nbf.v4.new_code_cell(SETUP),          # see the setup cell below
    nbf.v4.new_markdown_cell("..."),
    nbf.v4.new_code_cell("..."),
]
nbf.write(nb, "notebooks/02_game_score_and_production.ipynb")
```

Then execute it in place so the outputs are saved:

```
uv run python dev/make_notebook_02.py
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/02_game_score_and_production.ipynb
```

It must execute with **no errors**. If printing crashes with `UnicodeEncodeError` on Windows, set `PYTHONIOENCODING=utf-8` for the command.

**First code cell of every notebook**, so `salaries_terminal` can be imported from inside `notebooks/`:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd().parent))   # the project folder, one level up from notebooks/
import pandas as pd
pd.set_option("display.max_columns", 20)
from salaries_terminal.data import load_tables
tables = load_tables()
```

Explain this cell in one sentence ("this lets the notebook use the app's own code").

**Every notebook starts with:**
- a title;
- one paragraph: "what you'll learn";
- a small "where this fits" line: `database → data.py → metrics.py → flows.py → elements.py → Dash screen`, with this notebook's part in **bold**.

---

## Junior brief N1: `01_database_tour.ipynb`

> **You own:** `notebooks/01_database_tour.ipynb`, `dev/make_notebook_01.py`. Never edit app code.
> **Read first:** SPEC §5; `docs/reference/NBA_schema_current_2026-10-17.md` sections 1, 2, 10, 11.
>
> **Cover, in order:**
> 1. What DuckDB is: one file, a database you query with SQL, opened **read-only** here. Show the list of tables with their row counts.
> 2. `player_teamseason`, the main table.
>    - What one row is.
>    - Show the Celtics' 2025-26 regular-season rows (name, games, avg_pts, cash_salary).
>    - Point out a mid-season mover, if one exists in any team's 2025-26 rows (search for a player with 2 teams that season).
> 3. Per-game averages vs. counts (`games` is a count; stats are averages).
> 4. `stay`: an unbroken stretch with one team.
>    - Show one player's stays in order (Jrue Holiday or any player with ≥ 3 stays), with arrival and departure routes and the teams decoded from node ids.
>    - Explain `arrival_from` / `departure_to` → NODE → TEAM.
> 5. The route values and their counts (a small table each for arrival and departure).
> 6. Salary coverage: what share of regular rows have salary, per season (a small table).
>    - Why playoff rows are excluded (no salary).
>    - That rows without salary are left out of every number in v0.0.1.
> 7. What `load_tables()` returns: the six DataFrames, their shapes, and one line each on what they're for.

## Junior brief N2: `02_game_score_and_production.ipynb`

> **You own:** `notebooks/02_game_score_and_production.ipynb`, `dev/make_notebook_02.py`. Never edit app code.
> **Read first:** SPEC §6; `docs/reference/handwritten_notes_transcription.md` pages 4–5.
>
> **Cover, in order:**
> 1. The Chief's own formula: quote the handwritten Game Score formula and map each term to its column.
> 2. Compute Game Score **by hand** for one real Celtics row, term by term: a small table of column, value, weight, contribution, then the sum. Then show `add_game_score` gives the same number.
> 3. Season production = game score × games. Why: it turns a per-game average back into a season amount, so a player who played 70 games counts more than one who played 10.
> 4. Production per $1M for one player.
> 5. **The Chief's page-5 example, reproduced exactly:**
>    - Player A: 100, $1M → 100.
>    - Player B: 200, $10M → 20.
>    - Together: 300, $11M → **27.3**, not 60.
>
>    Do it with a tiny hand-made DataFrame and with `per_million`. Explain "divide the totals" = a salary-weighted average (finance: portfolio return, not the average of returns).
> 6. Percent of team: one example.
> 7. **Known issues, shown with real data:**
>    - Negative Game Scores exist: how many rows, the minimum.
>    - Tiny salaries blow up per $1M: show the SEC draft child for the Celtics default view (≈ 619 per $1M on a ~$62k salary).
>
>    Say these are known and deliberately left for later.

## Junior brief N3: `03_inflows_and_outflows.ipynb`

> **You own:** `notebooks/03_inflows_and_outflows.ipynb`, `dev/make_notebook_03.py`. Never edit app code.
> **Read first:** SPEC §7, §8, §14.
>
> Use the **default view** throughout: BOS, 2023-24 → 2025-26.
>
> **Cover, in order:**
> 1. The window and the team's rows (`team_window_rows`): how many there are, and how many are left out for no salary.
> 2. **Inflow by hand.**
>    - Show the SPEC §7a mapping table as markdown.
>    - Add a "group" column with `inflow_group`.
>    - Do a pandas pivot (`groupby` → sum production, sum salary → divide).
>    - Show that it equals the `inflow` part of `compute_flow_view`, and that it matches SPEC §14 (Draft 36.968, NBA 33.497, Free Agency 138.090).
>    - Show that the inflow percentages add to 100%, and explain why: every row has exactly one arrival.
> 3. **The free-agency checkbox.** Same thing with it off. Where the free agents went (NBA vs Else), and Direct vs Agents for one NBA child.
> 4. **Children.** The NBA group's children: the full list sorted by production, then the top 6 + "Other (4)". Show that Other's number comes from **summed totals** (17.533), not an average of the four.
> 5. **Outflow "For team".**
>    - The "departed in the window" rule, explained with one real departed stay and one still-on-roster player who is excluded.
>    - Group totals, matching SPEC §14.
> 6. **Outflow "For next team".**
>    - Follow one departing player to his next team's rows.
>    - Group totals (NBA 28.738, Free Agency 67.752).
>    - Why Else is "—" here.
>    - Why % can exceed or fall short of 100 here.
> 7. The final FlowView dict printed as pretty JSON. "This is everything the screen needs, and nothing else."

## Junior brief N4: `04_how_dash_draws_the_map.ipynb`

> **You own:** `notebooks/04_how_dash_draws_the_map.ipynb`, `dev/make_notebook_04.py`. Never edit app code.
> **Read first:**
> - SPEC §9, §10, §12, §13;
> - the code in `layout.py`, `elements.py`, `callbacks.py`, `assets/float.js`;
> - the skill's `references/contracts.md`.
>
> This is the notebook for someone who has **never used Dash**. **Cover, in order:**
> 1. **Dash in one picture.** A Dash app = a **layout** (a tree of components: boxes, dropdowns, the map) plus **callbacks** (Python functions that run automatically when an input changes, and update an output).
>    - Make a markdown diagram of this app's three callbacks:
>      ```
>      controls ──► update_view ──► flow-view (Store) ──┐
>      map clicks / Back ──► update_ui_state ──► ui-state (Store) ──┼──► render_map ──► map elements
>      mode toggle ─────────────────────────────────────┘
>      ```
>    - Explain `dcc.Store` as an invisible cell that holds data between callbacks.
>    - Explain that the browser shows the screen while Python does the math (client vs server), in two sentences.
> 2. **The three libraries and what each does here:**
>    - Dash: the app and callbacks;
>    - Dash Mantine Components: the dropdowns, toggles, checkbox, panels;
>    - Dash Cytoscape: the network map.
> 3. **What the map actually receives.** Call `build_elements(view, "Per $1M", {"expanded": None, "focus": None})` for the default view.
>    - Show the list as a small table (id, kind, label, x, y, classes), then one node and one edge as raw dicts.
>    - Explain `data`, `position`, `classes`, and how `styles.py` turns classes into colors.
> 4. **Same call with `expanded="in:NBA"`:** what was added. Then with `focus="in:NBA"`: what was removed, and the ghost.
> 5. **Call the callbacks as plain Python functions.** If they are defined inside `register_callbacks`, show the equivalent by calling `compute_flow_view` and `build_elements` in sequence. Simulate "user picks the Lakers" and "user switches to % of team", and show the changed labels.
> 6. **The layout tree:** print a short outline of `build_layout()` (component type and id, indented), so the Chief can map it to the screen.
> 7. **The float:** in plain words, `float.js` runs **in the browser only** (Dash serves every file in `assets/` automatically). It nudges each node a few pixels around its home `hx`/`hy`, and never touches the numbers. Quote 5–10 key lines of it.
> 8. **"How to change things" cheat-sheet** (a markdown table: "I want to… → change this file / constant"):
>    - default team and window → `config.py`;
>    - colors → `styles.py` / `COLORS`;
>    - node spacing → `elements.py` positions;
>    - top-6 children → `TOP_N_CHILDREN`;
>    - drift amount → `float.js`;
>    - the formula → `metrics.py`.

---

## Senior: review and close

1. Open each notebook. Check that:
   - it executed (outputs present, no error cells);
   - the numbers agree with SPEC §14;
   - the writing follows "The reader" rules;
   - nothing in `salaries_terminal/` was changed (`git status` / `git diff`).
2. Re-execute all four in one go to be sure they're reproducible:
   ```
   uv run jupyter nbconvert --to notebook --execute --inplace notebooks/01_database_tour.ipynb notebooks/02_game_score_and_production.ipynb notebooks/03_inflows_and_outflows.ipynb notebooks/04_how_dash_draws_the_map.ipynb
   ```
3. BUILD_LOG, commit `v0.0.1 phase 4: notebooks`, report.
   - Suggest a reading order (01 → 04) and say which notebook answers "how does Dash work".

## Done when

- all 4 notebooks execute cleanly with saved outputs;
- the numbers match;
- app code is untouched.
