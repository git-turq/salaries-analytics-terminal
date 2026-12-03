# Analytics Terminal Final

A local Dash app for exploring an NBA team's production, salary efficiency, roster movement, and dependence on its top contributors. This branch includes the flow map and a separate season comparison view.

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

## Using the dashboard

- **Team and seasons** select the NBA team and inclusive season range. The map combines all selected seasons.
- **Stat menu** sits above the map. Choose production points, points, rebounds, assists, steals, blocks, three-pointers made (3PM), or minutes.
- **Team card** shows the selected stat total, Top 3 share, and the three leading players with their totals.
- **Flow groups** show how players arrived on the left and where departing players went on the right. Click a group to open its sources or destinations. Use the magnifier to focus on a group. Back to full map or a click on the focused group returns to the overview.
- **Expanded groups** with more than seven entries show the six largest entries and a combined remaining box. Click that box to show all entries, then Show fewer to collapse them.
- **Names** switches between full team labels and nicknames.
- **Guide** opens an explanation of the calculations and controls from the map view.

### Top 3 share

Each player's selected stat is summed across the chosen seasons for the selected team. The three largest player totals are added and divided by the team's total. A player traded midseason contributes only the stats recorded for that team. Former players can appear among its leaders.

The player list and share use raw stat totals, including when the map is in per-$1M mode. A higher share indicates more concentrated output. The share is unavailable when the team total is zero or negative.

### Compare seasons

Click **Compare seasons** to open a dedicated table with one column per selected season. Each column shows the stat total, stat per $1M of salary, Top 3 share, and the three player leaders. Each year gets its own ranking, so its leaders can differ from the combined map's leaders.

Scroll horizontally to see additional years. Team, season, and stat selectors remain available. **Back to flow map** returns to the map with the same selections. Map-specific controls and the map are hidden while the comparison is open.

### Outflow and free agency

**For team** measures the selected-team stats from player stints that ended within the chosen seasons. **For next team** uses stats from those players' next NBA team within the same season range. Both modes divide percentages by the selected team's total. Next-team percentages can add up to more or less than 100%.

**Separate FA** gives free agency its own group on both sides. With it off, free-agent departures join NBA. Free-agent arrivals join NBA when a previous team is recorded and Other otherwise.

### Salary efficiency

Per $1M equals the selected stat total from rows with recorded positive salaries divided by those salaries in millions. The map compares each group's rate with the team's rate. For example, 1.2x team indicates 20% more output per $1M.

The map hides groups and source or destination boxes with less than $500,000 in recorded salary in per-$1M mode. Band thickness continues to represent raw stat totals. The season comparison displays raw totals and salary efficiency together.

### Kept and left

In the full map, with For team selected and per $1M off, the caption below the team card shows the selected stat's share from departing stints (left) and the remainder (kept). The values describe output during the selected period and weight departures by their contribution. A player who left and returned can have contributions from multiple stints.

### Other leagues

Other includes recorded moves involving the G League and international leagues. Draft entries can also identify a player's previous professional league. The repository includes 33 league logo files and a researched set of move corrections. Individual classifications remain estimates.

## Notebooks

The four notebooks include saved outputs and can be read in VS Code.

1. `notebooks/01_database_tour.ipynb` explains the database tables and row meanings.
2. `notebooks/02_game_score_and_production.ipynb` explains Game Score, production points, and salary efficiency.
3. `notebooks/03_inflows_and_outflows.ipynb` explains grouping, the stat menu, salary handling, and kept/left.
4. `notebooks/04_how_dash_draws_the_map.ipynb` explains the earlier map layout, callbacks, and browser rendering.

These notebooks document earlier builds. Top 3 and the separate season comparison were added afterward. Their current implementations are in `flows.py`, `comparison.py`, `callbacks.py`, and `assets/flowmap.js`.

To execute a notebook and replace its saved outputs, run this from the project folder.

```powershell
uv run --locked jupyter nbconvert --to notebook --execute --inplace notebooks/01_database_tour.ipynb
```

## Tests

```powershell
uv run --locked pytest -q
```

The current suite has 48 test cases across five files.

| File | Coverage |
|---|---|
| `tests/test_flows.py` | Flow totals, grouping, sorting, salary handling, selected stats, Top 3 totals, player names, and shares |
| `tests/test_cache.py` | Repeated-request caching and distinct entries for different stats |
| `tests/test_branding.py` | Team, conference, and league branding and logo paths |
| `tests/test_data_fix.py` | Database corrections for researched league moves |
| `tests/test_layout.py` | Required UI IDs, initial view visibility, map containment, and excluded legacy libraries |

These automated tests exercise calculations, data, and layout structure. Live dropdown interaction, horizontal scrolling, visual overlap, and switching views require a browser check. The suite has no dedicated automated comparison-table or view-switch callback tests.

## Known limitations

- The bundled database covers regular seasons from 2004-05 through 2025-26. The app reads this snapshot and performs no live scraping or automatic refresh.
- Stat totals are reconstructed from per-game averages multiplied by games played. Rounding in the source averages can produce small differences from published totals.
- Production points use Game Score, a box-score summary. The app does not predict wins or establish that a roster move caused a change in performance.
- Game Score and some production totals can be negative. A Top 3 share can exceed 100% when other players have negative contributions. The share is hidden for a zero or negative team total.
- Rows with missing or nonpositive salaries count toward raw stat totals and shares. Salary efficiency uses the rows with recorded positive salaries.
- Small salaries can inflate efficiency. The map applies a $500,000 display threshold, while the comparison shows each season's aggregate team rate.
- Multi-season map totals reward accumulated contribution and time with the team. Season comparison ranks each year separately. Different season lengths and player availability affect totals.
- Kept/left follows recorded team stints and their departures. Returning players may have both retained and departed stints in a selection.
- Next-team outflow depends on an identified next NBA team and available stats within the selected range.
- League-move classifications come from a one-time research pass and may contain uncertainty.
- Both entry points bind to localhost on port 8051 and use debug mode. Startup requires a free port. Google Fonts are loaded externally, with system fonts available as fallbacks.

## Project map

| File or directory | Purpose |
|---|---|
| `app.py` | Creates the Dash app, warms the default view, registers callbacks, and launches on port 8051 with debug mode |
| `main.py` | Alternate entry point that imports the same app and launches with the same port and debug setting |
| `pyproject.toml` | Python requirements, development dependencies, copy-mode installation, and pytest settings |
| `uv.lock`, `.python-version` | Locked package versions and requested Python version |
| `package.json`, `package-lock.json` | Tailwind build command and locked npm dependencies |
| `salaries_terminal/config.py` | Database path, defaults, stat definitions, salary threshold, Game Score weights, and fonts URL |
| `salaries_terminal/data.py` | Cached, read-only DuckDB loading into pandas |
| `salaries_terminal/metrics.py` | Game Score, selected stat totals, salary efficiency, and percentage calculations |
| `salaries_terminal/flows.py` | Team summaries, Top 3 leaders and share, and inflow/outflow data |
| `salaries_terminal/comparison.py` | One-season summaries and the horizontally scrollable comparison table |
| `salaries_terminal/cache.py` | Cached wrapper around flow calculations |
| `salaries_terminal/branding.py`, `salaries_terminal/branding/` | Team, conference, and league names, colors, and logo references |
| `salaries_terminal/guide.py` | In-app explanation of metrics and controls |
| `salaries_terminal/layout.py` | Header controls, map and comparison containers, Guide panel, and data stores |
| `salaries_terminal/callbacks.py` | Six callbacks for flow data, map rendering, view switching, comparison content, Guide visibility, and Guide content |
| `assets/flowmap.js` | Browser-side flow map, Top 3 display, kept/left caption, interactions, and resizing |
| `assets/season-comparison.css` | Comparison layout, season dividers, view visibility, and dropdown search scrolling styles |
| `assets/tailwind.css` | Compiled Tailwind stylesheet |
| `src/input.css` | Tailwind theme, component styles, and Dash overrides |
| `assets/logos/`, `assets/icons/`, `assets/sptlogo/` | Local team, conference, league, and application images |
| `db/nba.duckdb` | Bundled database used by the app |
| `db/backup/nba_before_v0.0.4.duckdb` | Database backup before the league corrections |
| `data_fix/other_league/` | Correction script, research CSV files, raw logos, and preparation scripts |
| `notebooks/` | Four explanatory notebooks with saved outputs |
| `dev/` | Development and notebook-generation helpers |
| `tests/` | Five automated test modules |
| `instructions/`, `docs/` | Historical implementation plans, reference material, and build logs |

## Maintaining the league data corrections

The bundled database already includes the corrections. To inspect what the correction script would do, run its default dry run from the project folder.

```powershell
uv run --locked python data_fix/other_league/apply_other_league_fix.py
```

To apply the researched corrections after restoring an earlier database, stop the app and run the script with `--apply`.

```powershell
uv run --locked python data_fix/other_league/apply_other_league_fix.py --apply
```

Restoring `db/backup/nba_before_v0.0.4.duckdb` over `db/nba.duckdb` replaces the active database and removes those corrections. Restart the app after changing the database so its cached tables are reloaded.
