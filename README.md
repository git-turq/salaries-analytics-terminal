# Salaries Analytics Terminal (v0.0.4b)

A one-screen, localhost-only Dash app (the Salaries Analytics Terminal) that draws a hub-and-spoke flow map for one NBA team over a window of seasons: where the team's players came from (left groups), where departing players went (right groups), and every number is production points and % of team's total production. Built to `instructions/v0.0.4/SPEC_v0.0.4b.md`.

## Run it (Windows, PowerShell)

Install Git and uv before the first launch. uv is available at https://docs.astral.sh/uv/getting-started/installation/. The first run needs internet access to download Python and dependencies.

Clone the final branch and launch it from PowerShell.

```powershell
git clone --single-branch --branch Analytics-Terminal-Final https://github.com/git-turq/salaries-analytics-terminal.git "Analytics Terminal Final"
cd "Analytics Terminal Final"
uv run --locked app.py
```

Open http://127.0.0.1:8051 after Dash starts. Use **Compare seasons** next to the stat menu to see each selected season side by side. Press Ctrl+C to stop the server.

For later launches, open PowerShell in the cloned folder and run `uv run --locked app.py` again. uv creates and manages the project's Python environment. Copy mode is configured in `pyproject.toml` to avoid hardlink errors.

The repository includes its database, logos, and compiled stylesheet. The app reads its local database during the demo. Both `app.py` and `main.py` launch with debug mode on.

If you edit Tailwind classes, rebuild the stylesheet.

```powershell
uv run --locked npm ci
uv run --locked npm run build:css
```

## What you're looking at

This is for the Chief — MIS major, finance/statistics minors, never used Dash.

- **The top bar:** the app name (doubles as the stat menu — 8 lowercase choices), then a Team dropdown (every option has that team's logo), Season start and end dropdowns, a Per $1M switch (between Seasons and Outflow), Outflow (For team / For next team as a segmented control), Separate FA (a toggle switch), Names (Full / Nickname), and a Guide button on the right.
- **The map (center):** a "production flow" heading, then the hub with the team's logo, city over nickname in team colors, and its total production points. Groups on the left (came from: Draft, NBA, Free Agency, Other) and right (went to: Free Agency, NBA, Other). Thick bands with the production number inside them connect each group to the hub. Below each group name, you see points and % side by side.
- **Clicking a group** opens its tiles beside it. NBA team tiles show the team's own logo and colors; college conference tiles show a conference logo; plain grey sources (Retired, No US college, etc.) are neutral. A group with more than 6 children shows "+k more" — click it to expand to every source, then click "Show fewer" to collapse again.
- **The magnifier** (a small circle above an open group's dot) zooms into that group and its children only, with a "Back to full map" button. Click the Back button or the stub to return.
- **Names toggle:** Full shows city over nickname; Nickname shows only the nickname.
- **Guide side panel:** opens from the right — explains how to read the map, the Game Score formula with a worked example, how % of team works, the outflow modes, Separate FA, the "+ more" feature, and what's left out.

**Per $1M switch:** sits between Seasons and Outflow. When on, every group and child shows its production per $1M of salary (a return ratio). Above the team rate = a higher return on that slice of payroll. A $500K salary floor hides groups whose total salary is below $500K (the ratio is meaningless at tiny salary levels); switching off per $1M mode shows them again.

**Other leagues (v0.0.4):** "Other" on the came-from side includes players who arrived from leagues outside the NBA (G League, Europe, China, Australia, …) and on the went-to side players who left for them. Draft can show the pro league a player came from before the draft. The Chief researched one answer per move; a one-time scripted, logged data fix applied the results. Treat any single move as a best estimate.

## Notebooks (read in this order)

Open in VS Code — outputs are already saved, so you can read them without running anything:

1. `notebooks/01_database_tour.ipynb` — what's in the database and what one row means.
2. `notebooks/02_game_score_and_production.ipynb` — the Game Score formula, the per-$1M math (including why totals are divided, not ratios averaged), and how to read per $1M as a return on that slice of payroll.
3. `notebooks/03_inflows_and_outflows.ipynb` — exactly how the map's numbers are built (v0.0.4b: stat menu, per $1M switch, unsalaried rows in totals/%, empty groups hidden).
4. `notebooks/04_how_dash_draws_the_map.ipynb` — **how Dash works**: layout, callbacks, the stored view, the clientside renderer, and how to change things.

To re-run any of them:

```powershell
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/01_database_tour.ipynb
```

## Tests

```powershell
uv run pytest -q
```

~36 tests: the golden numbers from the SPEC, children sorting, cache identity, branding correctness, layout IDs, and library checks.

## Known limitations (v0.0.4b)

- Tiny salaries (the minimum in the data is $4,608) can inflate per-$1M numbers (the $500K guard hides unratable boxes when per $1M is on; switching off shows them again).
- Game Score can be negative, so a node can be negative.
- Regular season only; Game Score is the default metric.
- Unsalaried rows count in totals and %, but not in per $1M (never a "—" on screen).
- Empty groups are hidden entirely (no placeholder drawn).

## Project map

| File | What it does |
|---|---|
| `app.py` | creates the Dash app, registers the callbacks, runs the server |
| `main.py` | same as `app.py`, for `uv run main.py` |
| `salaries_terminal/config.py` | paths, defaults, constants, Google Fonts URL |
| `salaries_terminal/data.py` | read-only DuckDB load into pandas (cached) |
| `salaries_terminal/metrics.py` | Game Score, production, per $1M, % of team |
| `salaries_terminal/flows.py` | inflow/outflow grouping rules → the FlowView dict (all the numbers) |
| `salaries_terminal/cache.py` | cached wrapper around `compute_flow_view` |
| `salaries_terminal/branding.py` | team colors, city/nickname split, logo URLs, conference logos |
| `salaries_terminal/guide.py` | builds the Guide panel's content |
| `salaries_terminal/layout.py` | the page: top bar, map area, panels, stores |
| `salaries_terminal/callbacks.py` | the four callbacks (view, rendering, panels, guide) |
| `assets/flowmap.js` | the browser-side map renderer (plain DOM + SVG in #flow-map) |
| `assets/tailwind.css` | generated Tailwind v4 stylesheet (never hand-edit) |
| `assets/icons/` | SVG icons for the Guide button |
| `src/input.css` | Tailwind v4 source (theme, components, Dash overrides) |
| `notebooks/` | the four explanatory notebooks |
| `tests/` | golden-number and structure tests |
| `db/nba.duckdb` | the database (opened read-only by the app) |
| `db/backup/nba_before_v0.0.4.duckdb` | pre-v0.0.4 backup (for undo) |
| `data_fix/other_league/` | the one-time data-fix script, its CSVs, and the build scripts that prepared them |
| `assets/logos/leagues/` | 33 league logos (G League, ACB, CBA, …) |
| `docs/BUILD_LOG.md` | what each phase did, command by command |

## Undoing the data fix

To undo the v0.0.4 data fix, stop the app and copy `db\backup\nba_before_v0.0.4.duckdb` back over `db\nba.duckdb`.

> ⚠ Re-running `uv run python salaries_terminal/load.py` (part 1's loader) would wipe this fix. After any reload, re-run `uv run python data_fix/other_league/apply_other_league_fix.py --apply` to re-apply it.
