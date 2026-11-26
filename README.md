# Salaries Analytics Terminal (v0.0.3)

A one-screen, localhost-only Dash app that draws a hub-and-spoke flow map for one NBA team over a window of seasons: where the team's players came from (left groups), where departing players went (right groups), and every number is production points and % of team's total production. Built to `instructions/v0.0.3/SPEC_v0.0.3.md`.

## Run it (Windows, PowerShell)

```powershell
uv sync
uv run npm run build:css
uv run app.py
```

Then open http://127.0.0.1:8050 (stop the server with Ctrl+C). `uv run main.py` also works.

⚠ If you change any CSS class name in `.py` or `.js` files, re-run `build:css` so the generated stylesheet stays in sync.

## What you're looking at

This is for the Chief — MIS major, finance/statistics minors, never used Dash.

- **The top bar:** the app name, then a Team dropdown (every option has that team's logo), Season start and end dropdowns, Outflow (For team / For next team as a segmented control), Separate FA (a toggle switch), Names (Full / Nickname), a Guide button on the right, and an under-panel button. No Metric or Mode selector — Game Score is the only metric, and the map always shows points and % together.
- **The map (center):** a "production flow" heading, then the hub with the team's logo, city over nickname in team colors, and its total production points. Groups on the left (came from: Draft, NBA, Free Agency, Other) and right (went to: Free Agency, NBA, Other). Thick bands with the production number inside them connect each group to the hub. Below each group name, you see points and % side by side.
- **Clicking a group** opens its tiles beside it. NBA team tiles show the team's own logo and colors; college conference tiles show a conference logo; plain grey sources (Retired, No US college, etc.) are neutral. A group with more than 6 children shows "+k more" — click it to expand to every source, then click "Show fewer" to collapse again.
- **The magnifier** (a small circle above an open group's dot) zooms into that group and its children only, with a "Back to full map" button. Click the Back button or the stub to return.
- **Names toggle:** Full shows city over nickname; Nickname shows only the nickname.
- **Guide side panel:** opens from the right — explains how to read the map, the Game Score formula with a worked example, how % of team works, the outflow modes, Separate FA, the "+ more" feature, and what's left out.

"Per $1M" is no longer shown on the map. It's still computed in the data, just not displayed.

## Notebooks (read in this order)

Open in VS Code — outputs are already saved, so you can read them without running anything:

1. `notebooks/01_database_tour.ipynb` — what's in the database and what one row means.
2. `notebooks/02_game_score_and_production.ipynb` — the Game Score formula and the per-$1M math (including why totals are divided, not ratios averaged).
3. `notebooks/03_inflows_and_outflows.ipynb` — exactly how the map's numbers are built (v0.0.3 architecture: cache, branding, browser-drawn map).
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

## Known limitations (v0.0.3)

- Tiny salaries (the minimum in the data is $4,608) can inflate per-$1M numbers (e.g. the SEC draft child shows ~619 per $1M).
- Game Score can be negative, so a node can be negative.
- Regular season only; Game Score only.
- Rows without salary are excluded from every number.
- The under panel is empty on purpose.
- Per-$1M is not shown on the map (still computed in the data).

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
| `assets/icons/` | SVG icons for Guide and under-panel buttons |
| `src/input.css` | Tailwind v4 source (theme, components, Dash overrides) |
| `notebooks/` | the four explanatory notebooks |
| `tests/` | golden-number and structure tests |
| `db/nba.duckdb` | the database (opened read-only by the app) |
| `docs/BUILD_LOG.md` | what each phase did, command by command |