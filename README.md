# Salaries Analytics Terminal (v0.0.1 pilot)

A one-screen, localhost-only Dash app that draws an SPLC-style flow map for one NBA team over a window of seasons: where the team's players came from (left), where departing players went (right), and every number is Game Score production per $1M of salary (or the share of the team's production). This is a working pilot built exactly to `instructions/SPEC_v0.0.1.md`.

## Run it (Windows, PowerShell)

```powershell
uv sync
```

```powershell
uv run app.py
```

Then open http://127.0.0.1:8050 (stop the server with Ctrl+C). `uv run main.py` also works.

## What you're looking at

- **The map (center):** the team node in the middle, inflow groups on the left (Draft, NBA, Free Agency, Else), outflow groups on the right (Free Agency, NBA, Else). Lines connect each group to the team; thicker lines mean bigger values. Nodes drift very slightly so the page feels alive (press Escape-free — it's just a browser animation, it never changes the numbers).
- **The controls (top-left):**
  - **Team** — any of the 30 NBA teams.
  - **Metric** — Game Score per $1M (the only metric in v0.0.1).
  - **Mode** — "Per $1M" or "% of team".
  - **Season start / end** — the window of seasons (start must be on or before end).
  - **Outflow** — "For team" (the production the player gave this team before leaving) or "For next team" (the production he gave his next team in the window).
  - **Separate free agency** — checked: Free Agency is its own group. Unchecked: free agents fold into NBA, and each NBA child shows a Direct (trades/waivers) vs Agents (free agency) split.
- **What one number means:** "Draft 37.0 per $1M" = for every $1M the Celtics paid players they had drafted, those players produced 37 Game Score points over the season. In "% of team" mode, "Draft 42.8%" = drafted players produced 42.8% of the team's salaried production. The team node always shows per $1M (it would always be 100%).
- **Clicking:** click a group to expand it into children (college conferences for Draft, teams for NBA/Free Agency); click again to collapse. A 🔍 button appears next to the expanded group — clicking it zooms into just that group and its children, with a small "→ Boston Celtics" stub showing the line back. Click "← Back to full map" or the stub to return. Changing any control collapses everything.
- **The side and under panels** are empty on purpose for v0.0.1. They start retracted so the map fills the screen; the "Side panel" and "Under panel" buttons in the title row bring them back.
- **"4 player-seasons left out (no salary)"** — rows without a salary are left out of every number in v0.0.1.
- **Hover grow (v0.0.2):** move the cursor near a group, the 🔍, or the focus-mode ghost and it grows slightly and holds still — move away and it shrinks back. Team and child nodes don't react (clicking them does nothing).
- **Edge numbers (v0.0.2):** every line shows the season production points of the node at its far end, and thicker line = bigger number on it. The team node shows its total production points above its per-$1M figure.

## Notebooks (read in this order)

Open in VS Code — outputs are already saved, so you can read them without running anything:

1. `notebooks/01_database_tour.ipynb` — what's in the database and what one row means.
2. `notebooks/02_game_score_and_production.ipynb` — the Game Score formula and the per-$1M math (including why totals are divided, not ratios averaged).
3. `notebooks/03_inflows_and_outflows.ipynb` — exactly how the map's numbers are built.
4. `notebooks/04_how_dash_draws_the_map.ipynb` — **how Dash works**: layout, callbacks, what the map receives, and a "how to change things" cheat-sheet.

To re-run any of them:

```powershell
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/01_database_tour.ipynb
```

## Tests

```powershell
uv run pytest -q
```

26 tests: the golden numbers from the SPEC (every number on the default Celtics view, computed independently by the project manager) plus structure checks on the map.

## Known limitations (deliberate in v0.0.1)

- Tiny salaries (the minimum in the data is $4,608) can inflate per-$1M numbers (e.g. the SEC draft child shows ~619 per $1M).
- Game Score can be negative, so a node can be negative.
- No other-league data (the `other_league` table is empty).
- Regular season only; Game Score only.
- Rows without salary are excluded from every number.
- The side and under panels are empty on purpose.

## Project map

| File | What it does |
|---|---|
| `app.py` | creates the Dash app, registers the callbacks, runs the server |
| `main.py` | same as `app.py`, for `uv run main.py` |
| `salaries_terminal/config.py` | paths, defaults, constants, colors |
| `salaries_terminal/data.py` | read-only DuckDB load into pandas (cached) |
| `salaries_terminal/metrics.py` | Game Score, production, per $1M, % of team |
| `salaries_terminal/flows.py` | inflow/outflow grouping rules → the FlowView dict (all the numbers) |
| `salaries_terminal/elements.py` | FlowView + UI state → the Cytoscape elements list |
| `salaries_terminal/styles.py` | the map's colors and stylesheet |
| `salaries_terminal/layout.py` | the page: panels, controls, the map, stores |
| `salaries_terminal/callbacks.py` | the four callbacks (numbers, clicks, drawing, panel toggles) |
| `assets/float.js` | the gentle node drift (browser-only) |
| `assets/style.css` | page CSS |
| `notebooks/` | the four explanatory notebooks |
| `tests/` | the golden-number and structure tests |
| `db/nba.duckdb` | the database (opened read-only by the app) |
| `docs/BUILD_LOG.md` | what each phase did, command by command |
