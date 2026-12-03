# Phase 1: Numbers, empty page, float (3 parallel builders + 1 tester)

**Needs:** Phase 0 done (`config.py` exists, duckdb and pandas installed, sanity counts OK).
**Produces:**
- `data.py`, `metrics.py`, `flows.py`: every number on the map, as a FlowView dict;
- the page shell with a **placeholder** map, so the look can be judged;
- `assets/float.js`, built and proven on a tiny demo app;
- `tests/test_flows.py`, passing the golden numbers.

The three tracks touch **different files**, so they run **at the same time**.

```
 Senior: prep ──┬── Junior A: backend (data, metrics, flows) ──┬── Junior T: golden tests ──┐
                ├── Junior B: page shell (layout, styles, app) ─┤                            ├── Senior: integrate, commit, report
                └── Junior C: float.js + demo ──────────────────┘                            │
```

## Senior: before the juniors

1. Re-read SPEC §5–§8 (backend), §9 and §11 (page), §13 (float).
2. Start Juniors A, B and C together, each with its brief below plus the standing rules from `00_START_HERE.md`.

---

## Junior brief A: backend

> **You own:** `salaries_terminal/data.py`, `salaries_terminal/metrics.py`, `salaries_terminal/flows.py`. Read but don't change `salaries_terminal/config.py`.
> **Read first:** `instructions/SPEC_v0.0.1.md` sections 2, 4, 5, 6, 7, 8 (closely, twice), and §14 for the numbers your code must produce.
>
> **What to build:** three plain-Python modules, no Dash imports. Given a team, a window of seasons, the free-agency checkbox and the outflow basis, they return the FlowView dict from SPEC §8.
>
> **`data.py`:** `load_tables()`, exactly as SPEC §5. Pattern:
> ```python
> import functools, duckdb
> from salaries_terminal.config import DB_PATH
>
> STAT_COLS = ["avg_pts", "field_goals", "fg_att", "fre_att", "free_thr", "off_rb",
>              "def_rb", "stls", "asts", "blks", "fouls", "tnvs", "games", "cash_salary"]
>
> @functools.lru_cache(maxsize=1)
> def load_tables() -> dict:
>     con = duckdb.connect(str(DB_PATH), read_only=True)
>     try:
>         pts = con.execute("SELECT * FROM player_teamseason WHERE season_type = 'regular'").df()
>         ...  # stay, team, player, college, season (SPEC §5 table)
>     finally:
>         con.close()
>     pts[STAT_COLS] = pts[STAT_COLS].astype(float)
>     return {"pts": pts, "stay": stay, ...}
> ```
>
> **`metrics.py`:** `add_game_score`, `per_million`, `percent_of` (SPEC §6). `per_million` returns `None` when the salary sum is 0 or NaN. Round nothing here; rounding is for display only.
>
> **`flows.py`:** suggested structure. Small functions, each with a docstring, because the notebooks will show them to a non-programmer:
> 1. `team_window_rows(tables, team_id, start, end) -> DataFrame`: the team's rows in the window, after `add_game_score`, merged with `stay` (on `stay_id`), `player` (on `player_id`) and `college` (left join on `college_id`). Add the columns `arrival_from_team` and `departure_to_team` by mapping the node ids through `dict(zip(team.node_id, team.team_id))`, and `conference_label` (SPEC §7a special labels).
> 2. `inflow_group(row, separate_fa) -> str` and `inflow_child(row, separate_fa) -> str`: one row in, one label out. These are plain `if` chains that copy the SPEC §7a tables. Use **team full names** for team children.
> 3. `departed_stays(tables, rows, start, end) -> DataFrame`: SPEC §7b. Compute each stay's last season over **all** its regular pts rows, `pts.groupby("stay_id").season.max()`, not just the window rows.
> 4. `outflow_group(...)` / `outflow_child(...)`: SPEC §7b tables.
> 5. `next_team_rows(tables, departed, start, end) -> DataFrame`: SPEC §7c "For next team". Each returned row must carry the departed stay's outflow group and child labels.
> 6. `summarize(rows, team_production) -> dict`: production, salary, per_1m, pct, players, rows. Uses salaried rows only.
> 7. `build_children(rows, child_col, team_production, split_col=None) -> list`: group, sort by production, top 6 + `"Other (k)"` (SPEC §7d). When `split_col` is given (separate FA off, NBA group), add the `direct` / `agents` sub-summaries.
> 8. `compute_flow_view(tables, team_id, start, end, separate_fa, outflow_basis) -> dict`: assembles SPEC §8. Groups always present (§7e), in the display order from §8.
>
> **JSON-safe output:** convert numpy numbers with `float(x)` / `int(x)`, and NaN with `None`. Check it with `json.dumps(view)`; it must not raise.
>
> **Self-check** before reporting. Create `dev/print_view.py`, which prints `json.dumps(compute_flow_view(load_tables(), "BOS", "2023-24", "2025-26", True, "For team"), indent=2)`. Run it:
> `PYTHONIOENCODING=utf-8 uv run python dev/print_view.py`
> Compare by eye with SPEC §14: Team per_1m ≈ 42.061, In Draft ≈ 36.968, In NBA ≈ 33.497, In Free Agency ≈ 138.090. Report the numbers you got. **If they don't match, re-read SPEC §6–§7 and find the rule you applied differently. Never adjust formulas to force a number.**

---

## Junior brief B: page shell

> **You own:** `app.py`, `main.py`, `salaries_terminal/layout.py`, `salaries_terminal/styles.py`, `assets/style.css`. Read but don't change `config.py`.
> **Read first:** SPEC §2, §3, §9, §10 (just the Cytoscape settings and positions), §11. Then the skill's `assets/network_app.py` and `references/contracts.md` → "DMC interface contract".
>
> **What to build:** the whole page as SPEC §9 draws it, with **no callbacks yet**:
> - controls with their ids and default values;
> - an empty side panel and an empty under panel;
> - the map showing a **placeholder** network, so the Chief can judge the look.
>
> **`app.py`** must look like this, so the skill's `check-app` can import `app`:
> ```python
> from dash import Dash, _dash_renderer
> _dash_renderer._set_react_version("19.2.4")      # must run before Dash(...)
> from salaries_terminal.config import APP_TITLE
> from salaries_terminal.layout import build_layout
>
> app = Dash(__name__, title=APP_TITLE)
> app.layout = build_layout()
> # Phase 2 adds: from salaries_terminal.callbacks import register_callbacks; register_callbacks(app)
>
> if __name__ == "__main__":
>     app.run(debug=True, host="127.0.0.1", port=8050)
> ```
> **`main.py`:** replace its contents with a 3-line launcher: `from app import app`, then under `if __name__ == "__main__":` call `app.run(debug=False, host="127.0.0.1", port=8050)`.
>
> **`layout.py`:** `build_layout()` returns `dmc.MantineProvider(...)` wrapping the full-screen flex layout from SPEC §9.
> - The team list comes from `config` constants for now. Hard-code the 30 teams as a list of `(team_id, full name)` in `layout.py`, read once from the DB by you while building (`SELECT team_id, team_fullname FROM team ORDER BY team_fullname`). Same for the 22 seasons. Phase 2 will switch to `load_tables()`.
> - Include the two `dcc.Store`s (`flow-view`, `ui-state` with default `{"expanded": None, "focus": None}`).
> - The Cytoscape uses the settings from SPEC §10 and `stylesheet=STYLESHEET` from `styles.py`.
> - For now, set `elements=PLACEHOLDER_ELEMENTS`, a module-level list in `layout.py` with a comment `# TEMPORARY: Phase 2 replaces this`. It holds the base map at SPEC §10 positions, with every class and label from §10–11:
>   - team "Boston Celtics\n42.1 per $1M";
>   - inflow Draft / NBA / Free Agency / Else;
>   - outflow Free Agency / NBA / Else;
>   - edges with made-up widths;
>   - Else as an `empty` node "Else\n—".
>
>   Every node's data includes `hx`/`hy` = its position.
>
> **`styles.py`:** `STYLESHEET` exactly from SPEC §11. Use the color classes `c-team`, `c-draft`, `c-nba`, `c-fa`, `c-else`.
> **`assets/style.css`:** only page-level things: `html, body { margin:0; height:100%; background:#f8f9fa; overflow:hidden; }`.
>
> **Check before reporting:**
> ```
> uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py
> uv run app.py
> ```
> Open http://127.0.0.1:8050 in a browser (Kilo's browser tool, if you have one) at about 1440×900.
> - The map must be visible, not blank. See the skill's diagnostics "Graph area is blank" if it is.
> - The page must not scroll.
> - The console must have no errors.
>
> Take a screenshot if you can, and put the path in your report.

---

## Junior brief C: float

> **You own:** `assets/float.js`, `dev/float_demo.py`, `dev/assets/float.js` (a copy for the demo).
> **Read first:** SPEC §13 (all of it) and §10 ("Every node's data also carries `hx` and `hy`").
>
> **What to build:** the gentle "alive" drift of the map nodes, in plain JavaScript (no libraries), proven on a tiny standalone demo app before the real map exists.
>
> **`dev/float_demo.py`:** a minimal Dash app. Copy the skill's `assets/network_app.py` and change it so that:
> - the Cytoscape `id="flow-map"`;
> - it has 5 nodes with preset positions and `data` including `hx`/`hy`, and one node with `kind: "team"`;
> - it uses `autoungrabify=True`, `userZoomingEnabled=False`, `userPanningEnabled=False`;
> - a `dmc.Text` shows `"tapped <id>"` from `tapNode`;
> - it runs on port **8051**.
>
> Dash loads `assets/` **next to the app file**, so the demo's copy of the script lives in `dev/assets/float.js`. Keep it identical to `assets/float.js`. When finished, copy it over.
>
> **The script:** follow SPEC §13 step by step. Starting point, verified by the PM on the pinned versions:
> ```js
> // Gentle node drift for the Salaries Analytics Terminal map. See SPEC §13.
> (function () {
>   function findCy() {
>     var root = document.getElementById("flow-map");
>     if (!root) return null;
>     var all = [root].concat(Array.prototype.slice.call(root.querySelectorAll("div")));
>     for (var i = 0; i < all.length; i++) {
>       if (all[i]._cyreg && all[i]._cyreg.cy) return all[i]._cyreg.cy;
>     }
>     return null;
>   }
>   // ... tick every 300 ms: for each node with data('hx') that is not node.animated():
>   //     pick target within ±6 px (±3 for kind 'team'), node.animate({position:{x,y}},
>   //     {duration: 2500-4500 random, easing: 'ease-in-out-sine'}).
>   //     If > 20 px from home: node.stop(true); node.position({x: hx, y: hy}).
>   // ... skip everything if prefers-reduced-motion. Wrap the tick body in try/catch.
> })();
> ```
>
> **Check before reporting:** `uv run python dev/float_demo.py`, then open http://127.0.0.1:8051.
> - Nodes drift slowly and slightly; it should look alive, not shaky or bouncy.
> - They can't be dragged.
> - Clicking a node still updates the "tapped" text.
> - The console has no errors.
>
> If you can run JavaScript in the browser, confirm that `document.getElementById('flow-map')` (or a child `div`) has `_cyreg.cy`. Report what you saw. **If the instance can't be found, stop and report.** Don't try other hacks.

---

## Junior brief T: golden-number tests (start **after Junior A reports done**)

> **You own:** `tests/test_flows.py` only. **Never edit** anything in `salaries_terminal/`.
> **Read first:** SPEC §8 (FlowView shape) and §14.
>
> Write the `test_flows.py` half of SPEC §14:
> - one module-level `tables = load_tables()`;
> - a small helper `node(view, side, key)` that finds a group or child in the FlowView;
> - one `pytest.approx(expected, abs=0.01)` assertion per table row;
> - `is None` checks for the None rows;
> - the "inflow % adds to 100 (±0.05)" check, for both checkbox states.
>
> Child keys use team full names (`"in:NBA:San Antonio Spurs"`) and `"in:NBA:Other (4)"`.
>
> Run: `uv run pytest tests/test_flows.py -q`
> Report the exact last 15 lines of output. For each failure, give the expected number, the actual number and the node. **Do not change expected numbers.**

---

## Senior: integrate and close

1. Review A's code against SPEC §7 line by line. This is where the meaning of the whole app lives. Pay most attention to:
   - the outflow "departed in window" rule (last season over **all** rows);
   - "For next team" `≥` vs `>`;
   - "divide totals, never average ratios";
   - top-6 + Other using production order.
2. `uv run pytest tests/test_flows.py -q` must pass. If not: diagnose with SPEC §14's rule (find the differing rule; don't force numbers).
3. Run `uv run app.py`, look at the placeholder page yourself, and check C's demo.
4. BUILD_LOG, commit `v0.0.1 phase 1: backend, shell, float`, then report to the Chief. **In the report, ask the Chief to look at the placeholder page** (`uv run app.py`) and the float demo (`uv run python dev/float_demo.py`) and approve or adjust: colors, spacing, drift amount. This is their first visual checkpoint.

## Done when

- golden tests pass;
- `check-app` passes;
- the placeholder page shows the full layout without scrolling;
- the float demo drifts and taps still work.
