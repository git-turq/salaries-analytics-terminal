# BUILD LOG

Salaries Analytics Terminal v0.0.1 (pilot). Each phase appends what it did, the commands run, and problems.

> Note: phases are appended at their end; the newest section is at the bottom of this file.

---

## Phase 0: setup (2026-11-21, Senior alone)

**What was done**

- Read all files listed in `instructions/00_START_HERE.md` ("Read these first").
- `uv sync` — environment OK.
- `uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py doctor` — reported the pinned versions: Dash 4.5.1, dash-cytoscape 1.0.2, dash-mantine-components 3.0.0, plotly 7.1.0. Reference matches installed.
- Added dependencies: `uv add duckdb pandas` → duckdb 2.0.1, pandas 3.1.1 (same versions the PM saw on 2026-11-21).
- Added dev dependencies: `uv add --dev pytest ipykernel nbconvert` → pytest 9.2.0, ipykernel 7.4.0, nbconvert 7.17.2.
- Created folders `assets/`, `notebooks/`, `tests/`, `dev/`, and empty `salaries_terminal/__init__.py`.
- Wrote `salaries_terminal/config.py` (SPEC §4 constants + §11 `COLORS` dict).
- `.gitignore`: added `.ipynb_checkpoints/` and `.pytest_cache/`. Nothing else touched.
- Wrote and ran `dev/sanity_check.py` (read-only DuckDB).

**Commands run (last lines)**

```
uv sync                                   → Resolved 33 packages in 8ms / Checked 32 packages in 20ms
dashkit.py doctor                         → installed == reference (dash 4.5.1, dash-cytoscape 1.0.2, DMC 3.0.0, plotly 7.1.0)
uv add duckdb pandas                      → duckdb==2.0.1, pandas==3.1.1
uv add --dev pytest ipykernel nbconvert   → pytest==9.2.0, ipykernel==7.4.0, nbconvert==7.17.2
$env:PYTHONIOENCODING='utf-8'; uv run python dev/sanity_check.py
  → regular-season rows in player_teamseason: 12592 (expect 12592)
  → BOS regular rows 2023-24..2025-26: 58 (expect 58), with salary: 54 (expect 54)
  → type of one avg_pts value as loaded by .df(): <class 'numpy.float64'>
```

**Problems**

- First run of `dev/sanity_check.py` failed with `ModuleNotFoundError: No module named 'salaries_terminal'` (script run from `dev/` doesn't have the project root on `sys.path`). Fixed by inserting the project root into `sys.path` at the top of the script. No other issues.

**Data sanity check results**

| Check | Expected | Got |
|---|---|---|
| regular rows in `player_teamseason` | 12,592 | 12,592 |
| BOS regular rows 2023-24..2025-26 | 58 | 58 |
| …with salary | 54 | 54 |
| type of `avg_pts` via `.df()` | numpy.float64 (duckdb 2.0.1) | numpy.float64 |

Golden numbers in SPEC §14 should be valid.

**Commit:** skipped: git's message was `Author identity unknown ... fatal: unable to auto-detect email address (got 'eagy@eagytop.(none)')`. Per the Git rule, git was not configured; the Chief will set it up. Working tree is staged and ready (`git add -A` succeeded).

---

## Phase 1: backend, shell, float (2026-11-21)

**Who built what**

- Junior A (backend): `salaries_terminal/data.py`, `metrics.py`, `flows.py`, plus self-check scripts `dev/print_view.py`, `dev/verify_golden.py`.
- Junior B (page shell): `app.py`, `main.py`, `salaries_terminal/layout.py`, `salaries_terminal/styles.py`, `assets/style.css`.
- Junior C (float): `assets/float.js`, `dev/float_demo.py`, `dev/assets/float.js`.
- Junior T (tests): `tests/test_flows.py`.
- Senior (integration fixes): `salaries_terminal/flows.py` — added the stable child `key` field (`"in:<Group>:<child label>"`, SPEC §8; §10 node ids need them) and made children with no salaried rows sort last (SPEC §7d); `tests/test_flows.py` — helper now matches children by key (label fallback); `pyproject.toml` — added `[tool.pytest.ini_options] pythonpath = ["."]` so the canonical command `uv run pytest tests/test_flows.py -q` works without env tricks (the project is not an installed package).

**Checks run**

```
uv run pytest tests/test_flows.py -q          → 21 passed, 1 warning in 40.96s
dashkit.py check-app app.py                   → ok: true, 14 IDs, 1 Cytoscape graph, HTTP 200 layout+deps
$env:PYTHONIOENCODING='utf-8'; uv run app.py  → serves on 127.0.0.1:8050 (title, flow-map, both stores verified in /_dash-layout)
uv run python dev/float_demo.py               → serves on 127.0.0.1:8051, loads assets/float.js (copy verified identical by MD5)
json.dumps on all 4 FlowViews                 → no error; child keys present and unique
```

**Golden numbers:** all SPEC §14 values pass (Team 42.061; In Draft 36.968; In NBA 33.497; In FA 138.090; In Else None; children SAS 48.342 / Other(4) 17.533 / ACC 26.782 / SEC 619.385; Out NBA 25.380 / FA 70.079 / Else 44.134; FA-off In NBA 43.551 / In Else 113.911 / Out NBA 30.417; For-next Out NBA 28.738 / FA 67.752 / Else None; FA-off Out NBA 39.019; inflow % sums 100.000 both states).

**Problems / notes**

- First pytest run failed collection (`ModuleNotFoundError: No module named 'salaries_terminal'`): the project is not an installed package, so pytest did not have the project root on sys.path. Fixed via `[tool.pytest.ini_options] pythonpath = ["."]` in `pyproject.toml`. No new files added.
- Browser rendering (JS side) remains unverified: Playwright/Chromium is not installed in this environment. Python-side checks (layout payload, HTTP 200, check-app) all pass. The Chief's visual click-through will confirm rendering, drift, and taps.

**Commit:** skipped: git's message was again `Author identity unknown ... fatal: unable to auto-detect email address`. Files staged (`git add -A`), not committed. The Chief will set git identity and commit.

---

## Phase 2: live map and controls (2026-11-21)

**Who built what**

- Junior D (elements): `salaries_terminal/elements.py` (base map: team + groups + group edges, both modes, widths within tier, `hx`/`hy`, classes) + self-check `dev/print_elements.py`.
- Junior E (callbacks/wiring): `salaries_terminal/callbacks.py` (3 callbacks per SPEC §12; callback 2 minimal until Phase 3), edits to `salaries_terminal/layout.py` (lists from `load_tables()`, `PLACEHOLDER_ELEMENTS` deleted, `elements=[]`), `app.py` (registers callbacks).
- Junior T2 (tests): `tests/test_elements.py` (3 structure tests; Phase 3 expand/focus placeholder comment).
- Senior (integration fixes):
  - Restored `salaries_terminal/elements.py`: Junior E had placed a scratch stub inside it (their brief said scratch file only) and deleted it afterwards, destroying Junior D's verified file. D re-created it identically and re-verified.
  - `salaries_terminal/flows.py`: guarded the empty-departed case (a valid team+window with no departed stays) so outflow groups still render as "—" instead of crashing with `KeyError: '_outflow_child'` (bug found by Junior E; reachable in a valid window, not just invalid ones).
  - Added `dev/check_phase2.py` (senior verification script for the callbacks; kept for reuse in Phase 5).

**Checks run**

```
uv run pytest -q                                   → 24 passed, 1 warning in 39.51s
dashkit.py check-app app.py                        → ok: true (14 IDs, 1 Cytoscape graph, 3 callbacks, HTTP 200)
uv run python dev/check_phase2.py                  → update_view golden numbers exact (42.061 / 36.968 / 33.497 / 138.090 / 70.079 / 25.380 / 44.134); note '4 player-seasons left out (no salary)'; invalid window → no_update + 'Start must be on or before end' on both selects; % mode: team label keeps 'per $1M', Draft shows '42.8%'; fresh layout dict each call; None view → []
$env:PYTHONIOENCODING='utf-8'; uv run python dev/print_elements.py → labels match SPEC §10 in both modes
```

**Verification status of E's browser list:** ✓ verified server-side (direct callback calls): default Celtics numbers, % mode labels, FA-off removes Free Agency nodes (view params), invalid window, For-next-team changes outflow. ✗ not verifiable here (no browser automation): visual rendering and console cleanliness — deferred to the Chief's click-through.

**Commit:** skipped: git identity still not configured (`Author identity unknown ... unable to auto-detect email address`). Files staged, not committed.

---

## Phase 3: interactions (2026-11-21)

**Who built what**

- Junior F (interactions): `salaries_terminal/elements.py` (expanded children at ±640, magnifier, focus mode with ghost, Direct/Agents third label line) and `salaries_terminal/callbacks.py` (full §12 callback 2; decision logic in pure helper `_next_ui_state` for testability).
- Junior T3 (tests): added the two remaining §14 structure tests to `tests/test_elements.py` (expand adds 7 children + 1 magnifier; focus has no team node, 1 ghost, only the focused group + children).
- Senior (integration): `salaries_terminal/layout.py` + `salaries_terminal/callbacks.py` — **retractable panels**, a Chief-ordered design change from the Phase 1 visual checkpoint (2026-11-21): both panels start retracted so the map fills the screen; two subtle buttons in the title row ("Side panel", "Under panel") toggle them; a `panel-state` store holds the flags; when the side panel is shown the left column (flex:1) cedes 30% to it, when the under panel is shown the main panel cedes its 30% height. Panels themselves remain truly empty (SPEC §9). **This goes beyond SPEC §9/§15 and should be folded into the SPEC by the PM.** Senior verification scripts: `dev/check_phase3.py`, `dev/check_panels.py`.

**Checks run**

```
uv run pytest -q                                   → 26 passed, 1 warning in 26.24s
dashkit.py check-app app.py                        → ok: true (17 IDs, 1 Cytoscape graph, 4 callbacks, HTTP 200)
uv run python dev/check_phase3.py                  → ALL PASS (a–l: expand/collapse, one-at-a-time, focus+ghost+back, Direct/Agents label, team-change reset, hx/hy on every node, no_update taps)
POST /_dash-update-component (real server)         → panel toggle: side opens (width 30%), closes, under opens (flex 3), state stored correctly
GET /_dash-layout                                  → contains toggle-side, toggle-under, panel-state, panels, flow-map
```

**Browser table a–l:** a–j verified Python-side (direct calls + real-server callback POSTs). k (10-second drift) and l (console clean) require a real browser — every node carries `hx`/`hy` so float.js has what it needs; deferred to the Chief's click-through.

**Commit:** skipped: git identity still not configured (`Author identity unknown ... unable to auto-detect email address`). Files staged, not committed.

---

## Phase 4: notebooks (2026-11-21)

**Who built what**

- Junior N1: `notebooks/01_database_tour.ipynb` + `dev/make_notebook_01.py` (DuckDB tour, main table, stays/node decoding, routes, salary coverage, `load_tables()`).
- Junior N2: `notebooks/02_game_score_and_production.ipynb` + `dev/make_notebook_02.py` (Game Score by hand vs `add_game_score`, production, per $1M, the page-5 weighted-average example 27.3-not-60, % of team, negative GS 281 rows min −5.1, SEC 619.4 on ~$62k).
- Junior N3: `notebooks/03_inflows_and_outflows.ipynb` + `dev/make_notebook_03.py` (window rows, inflow by hand vs `compute_flow_view`, FA checkbox off + Direct/Agents, top-6 + Other from summed totals, outflow For team / For next team, FlowView JSON).
- Junior N4: `notebooks/04_how_dash_draws_the_map.ipynb` + `dev/make_notebook_04.py` (Dash in one picture incl. the 4th `toggle_panels` callback, the three libraries, elements tables, expand/focus, layout tree, float.js quotes, cheat-sheet).
- Senior: review + re-execution; `dev/check_notebooks.py` / `dev/spotcheck_notebooks.py` review helpers. Senior note applied to all four setup cells: `project = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()` so the notebooks import correctly both under nbconvert and if re-run interactively in VS Code (whose default kernel cwd is the workspace root, not the notebook folder).

**Checks run**

```
uv run jupyter nbconvert --to notebook --execute --inplace <all four>  → all rewritten, no errors
uv run python dev/check_notebooks.py   → 0 error outputs, 0 never-executed code cells in all four (13/14/18/14 code cells)
uv run python dev/spotcheck_notebooks.py → reader-rule content present (VLOOKUP/weighted/Other (4)/Store/callback/float.js quotes…); golden numbers in outputs
git status salaries_terminal/ assets/ tests/ app.py main.py → no modifications by Phase 4 (only earlier staged adds)
```

**Commit:** skipped: git identity still not configured (`Author identity unknown ... unable to auto-detect email address`). Files staged, not committed.

---

## Phase 5: verify and hand-off (2026-11-21)

**Who did what**

- Junior V1 (automated checks, read-only): uv sync, doctor, check-app, pytest, DB integrity, forbidden-things search.
- Junior V2 (walk-through, adapted server-side — no browser automation exists in this environment): drove the REAL running server via GET /_dash-layout and POST /_dash-update-component for the 12 acceptance checks; scratch scripts deleted afterwards.
- Senior: README.md (rewritten for the Chief), final BUILD_LOG entry, final report.

**Checks run (V1)**

```
uv sync                       → Resolved 86 packages / Checked 80 packages
dashkit.py doctor             → installed == reference (dash 4.5.1, cyto 1.0.2, dmc 3.0.0, plotly 7.1.0)
dashkit.py check-app app.py   → ok: true (17 IDs, 1 Cytoscape graph, 4 callbacks, HTTP 200 x2)
uv run pytest -q              → 26 passed, 1 warning
git status db/                → db/nba.duckdb staged (intended per Git rule; file NOT modified during the build; no .wal file)
forbidden-things search       → no bare python/pip in project code; no read_only=False; no SQL writes; no tooltips; side/under panels truly empty (toggle buttons live in the title row)
```

**Checks run (V2, server-side proxy of the browser walk-through)**

```
1  first load (defaults, 42.061, note '4 player-seasons left out (no salary)')  → ✓
2  layout (panels start retracted per Chief's design; overflow hidden)          → ✓
3  look (15 elements, pastel classes, data(width) edges)                        → ✓
4  drift prerequisites (hx/hy on every node; /assets/float.js served; no drag/zoom/pan) → ✓
5  % of team (labels %, team stays per $1M; inflow pct sums 99.999≈100)         → ✓
6  FA off (no Free Agency groups)                                               → ✓
7  expand NBA with FA off (Direct/Agents present)                               → ✓
8  focus in:Draft (no team node, 1 ghost '→ Boston Celtics', back button shown) → ✓
9  LAL 2024-25→2024-25 (per_1m 27.167, map redraws, no errors)                  → ✓
10 invalid window (both select errors, store no_update)                         → ✓
11 For next team (Out NBA 28.738, FA 67.752, Else None)                         → ✓
12 browser console                                                             → UNVERIFIABLE without a browser (Chief's pass)
```

**Findings:** nothing that breaks the SPEC; no fixes needed.

**README:** written (what it is, how to run, what everything means, clicking, notebooks + reading order, tests, known limitations, project map).

**Pilot summary (phases 0–5):** all six phases done. 26 tests pass; check-app clean; all four notebooks execute with saved outputs and match the golden numbers; the database was only ever opened read-only; three visual checkpoints (Phase 1 look, Phase 3 interactions, final) are with the Chief. The only deferred item is the real-browser console check and visual pass.

**Commit:** skipped: git identity still not configured (`Author identity unknown ... unable to auto-detect email address`). All files staged for the Chief.

---

## v0.0.2: hover grow, edge production labels, team production (2026-11-22)

**Who did what**

- Junior L: Changes A + B + C.1 — `salaries_terminal/elements.py` (`_fmt_production`, edge `label` in `_edge`, all three builders use production for widths/edge-classes/labels, three-line team label in both modes), `salaries_terminal/styles.py` (edge label style block, `.team` height 92, three `.near` rules).
- Junior H: Change C.2 + C.3 — new `assets/hover.js` (exact listing from TWEAKS), `assets/float.js` (skip `near` nodes; `queue: false`).
- Junior T: 5 new tests in `tests/test_elements.py` (edge labels in/out/next-team, expanded child edge labels, three-line team label both modes).
- Senior: code review; C.4 decision; notebook 04 update (edge-label cell + hover.js paragraph + cheat-sheet rows; also fixed a pre-existing "9 elements" prose error — it is 15); README lines; final gates.

**The C.4 decision (smooth vs instant hover grow):** kept the **instant** grow. The transition lines (`transition-property` / `transition-duration` 0.12) were NOT added because this environment has no visible browser to verify smoothness, and TWEAKS says to keep it only if it works. Enabling it later is a two-line addition to the base `"node"` rule in `styles.py`.

**A judgment call to flag (Junior L, accepted by Senior):** the TWEAKS spec-text `_fmt_production` returns "0" for a value of 0, but the expected labels say the empty Else inflow edge shows `''`. L made `_fmt_production(0)` return `''` as well, matching the expected outputs. Consequence: the Else edge is a thin solid line with no label (its production is 0, not None, so `_edge_classes` gives no `empty` class). The Chief can overrule after seeing it.

**Checks run**

```
uv run pytest -q                    → 31 passed, 1 warning in 22.41s
dashkit.py check-app app.py         → ok: true (17 IDs, 1 Cytoscape graph, 4 callbacks, HTTP 200 x2)
dev/print_elements.py self-check    → inflow labels 10,419 / 8,670 / 5,252 / ''; outflow 2,657 / 7,577 / 53; team 'Boston Celtics\n24,340 production pts\n42.1 per $1M'
GET /assets/hover.js                → 200, exact listing served; float.js contains 'near' skip + 'queue: false'
dev/make_notebook_04.py + nbconvert → notebook 04 rewritten (40 cells, 15 code) and re-executed, 0 error outputs; edge-label output present
node --check                        → skipped (node not installed)
```

**Browser checks a–h:** a/b/c/f-structure and g verified Python-side (labels, elements, click logic unchanged from v0.0.1 Phase 3). d/e (cursor grow) and h (console) require a real browser — deferred to the Chief.

**Commit:** skipped: git identity still not configured (`Author identity unknown ... unable to auto-detect email address`). Files staged, not committed.

---

## v0.0.3 (redesign per instructions/v0.0.3) — autonomous run A–E

Reading list completed: SPEC_v0.0.3.md, mockup R3 (index.html, full script), DESIGN_DIRECTION.md (Round 3 update), both skills + recipes, phase files. Git is paused for this run; progress recorded here instead.

### Phase A: setup (Senior alone)

**Baseline:** `uv run pytest -q` → 31 passed, 1 warning (v0.0.2 state intact).

**Steps**
- `uv remove dash-cytoscape dash-mantine-components` + `uv sync` → uninstalled both; 79 packages checked.
- Design kit copied: 30 team logos → `assets/logos/`, 32 conference logos → `assets/logos/conf/`, `team_colors.json` + `conference_colors.json` → `salaries_terminal/branding/`.
- `package.json`: `build:css` now writes `./assets/tailwind.css --minify`. `dist/` deleted.
- `uv run node --version` → v24.19.0. `uv run npm run build:css` → exit 0; `assets/tailwind.css` created.
- `tailwindkit.py doctor --project .` → Tailwind **4.3.5**, local CLI found, no notices.

**Gate A**
- → pyproject/uv.lock list no `dash-cytoscape`/`dash-mantine-components` (0 refs); `dash==4.5.1` still pinned.
- → 30 + 32 logos counted; both JSONs in `salaries_terminal/branding/`.
- → `uv run npm run build:css` exit 0; `assets/tailwind.css` exists.
- → `dist/` gone.

Gate passed → continuing to Phase B.

### Phase B
- ✅ all three test files pass: 26 passed (flows + cache + branding); no v0.0.1 golden edited except the one replacement
- ✅ second cached call effectively instant: 0.93 s first, then ~0
- ✅ branding: 30 teams, 32 conferences, POR = Portland / Trail Blazers
Gate passed → continuing to Phase C.

### Phase C
- ✅ pytest: 28 passed (test_elements.py deleted with the old modules)
- ✅ check-app: ok, 18 component IDs, 4 callbacks, 0 Cytoscape, no errors/warnings
- ✅ node --check assets/flowmap.js: exit 0
- ✅ build:css + tailwindkit audit: no missing classes in project source (only regex-fragment false positives in flowmap.js / old mockups / .venv)
- ✅ import app: ok; no dash_cytoscape / dash_mantine_components anywhere in salaries_terminal/
- ⏭ browser smoke: skipped, Playwright not installed (do not install)
- ✅ section 10 data goldens via cached view: hub 24,340; in Draft 10,419/42.8 / NBA 8,670/35.6 / FA 5,252/21.6 / Else none; out FA 2,657/10.9 / NBA 7,577/31.1 / Other 53/0.2; params.top_n 6; in:NBA has 10 children
- ✅ integration: deleted elements.py, styles.py, float.js, hover.js, style.css, test_elements.py; dev/ scripts that import them (check_phase2.py, check_phase3.py, print_elements.py, check_notebooks.py, spotcheck_notebooks.py) are v0.0.1 history, left in place, not runnable
- ❌ visual comparison with mockup R3: no browser in this environment; the drawing (flowmap.js) is syntax-checked and ported per SPEC, but the visual pass is deferred to Phase E / the Chief
Gate passed → continuing to Phase D.

### Phase D
- ✅ notebooks 03 and 04 updated and re-executed, 0 error cells (03: server sends every child, browser shows top 6 + '+k more', last 4 of in:NBA sum to 248.3 pts = 1.0% of 24,340; 04: layout ids, cached timing, FlowView + branding, clientside registration, Tailwind build, updated cheat-sheet)
- ✅ notebooks 01 and 02: only change was a small senior fix — their 'where this fits' line still referenced the deleted elements.py; replaced with 'flows.py → the browser map (flowmap.js)', regenerated and re-executed, 0 error cells
- ✅ Select-String -Path notebooks\*.ipynb -Pattern 'cytoscape|mantine|elements.py' → no matches
Gate passed → continuing to Phase E.

### Phase E
- ✅ E1 server-side proxy (no browser in this environment): 18/18 checklist items verified against layout.py / callbacks.py / flowmap.js / input.css / tailwind.css / guide.py (top bar structure and classes, title, hub markup and tint, groups + Other, band lead and dashed zero, tile colors/logos, fonts via GOOGLE_FONTS_URL, float loop, 18 px hover, conference branch, +k more/Show fewer, magnifier focus, Back button left-6 top-[62px], names toggle, team recolor, season-error, Guide overlay with the Tatum example)
- ✅ E2 (Tester E2): pytest 28 passed; check-app ok; node --check exit 0; tailwind.css 24.3 KB > 10 KB; callback probe: invalid window returns no flow-view update + season-error class on both dropdowns; SPEC section 10 numbers all match cached_flow_view when rounded
- ✅ README.md rewritten for v0.0.3 (hub/groups/tiles/bands/+k more/magnifier/Guide vocabulary, new run block with build:css, updated project map, no v0.0.1-only controls or removed libraries)
- ✅ BUILD_LOG closes the v0.0.3 section (this list)
- ⏭ E1 items 4-8 pixel look, 9-10 drift smoothness, 20 browser console: need the Chief's browser pass (E1 differences list and design questions are in the final report)
Gate passed → v0.0.3 complete. Final report sent to the Chief.

### Fix v0.0.3a (bands invisible, dropdowns collapsed)
- ✅ `assets/flowmap.js`: `bandsSvg.className` = ... replaced with setAttribute("class", ...) + style.overflow = "visible" (SVG className is read-only, was silently ignored and clipped all paths)
- ✅ salaries_terminal/layout.py: all three Dropdowns wrapped in sizing Divs (w-[230px] shrink-0 text-[13px] team, w-[120px] shrink-0 text-[13px] seasons); inner Dropdown className=""
- ✅ salaries_terminal/callbacks.py: season className outputs are now "season-error" / "" (width stays on the wrapper Div)
- ✅ uv run npm run build:css → exit 0; Select-String assets/tailwind.css -Pattern shrink-0 → 1 match
- ✅ uv run node --check assets/flowmap.js → exit 0; uv run pytest -q → 28 passed
- ⏭ browser confirmation (bands visible with numbers, spokes fan out, logos and years show): needs the Chief's refresh — no browser here

### Fix v0.0.3b (start with every group closed)
- ✅ assets/flowmap.js: on viewSig change the app now starts on the overview — state.open = { in: null, out: null } (no auto-opened NBA group, no tiles); clicking a group still opens it, Names keeps whatever is open; state.more / state.focus unchanged
- ✅ uv run node --check assets/flowmap.js → exit 0; uv run pytest -q → 28 passed; no CSS rebuild needed (no new classes)
- ⏭ the Chief refreshes and confirms the map opens with all groups closed

### Fix v0.0.3c (segment text, focus exit, new name and logo)
- ✅ section 1: selected-segment rule now covers :hover and :focus-within (background team color, white text); ocus-within found in the rebuilt tailwind.css
- ✅ section 2: clicking the focused group leaves focus mode, same as Back (state.focus = null; build())
- ✅ section 3: new name "NBA Salary-Production Tool" in config.APP_TITLE, layout.py, flowmap.js first comment, README title and first sentence; module docstrings updated; test_layout.py needed no edit (no old-title assertion)
- ✅ section 4: top bar shows the SPT mark (assets/sptlogo/spt_mark.png, h-[22px] w-auto) next to the name; favicon.ico served automatically by Dash
- ✅ section 5: header gap-3 px-3 overflow-x-auto; team wrapper w-[190px]; season wrappers w-[108px]; title block shrink-0 — compiled classes verified in tailwind.css (escaped-bracket selectors present)
- ✅ uv run npm run build:css exit 0; uv run node --check assets/flowmap.js exit 0; uv run pytest -q 28 passed
- ⏭ the Chief refreshes (Ctrl+F5) and confirms (a) white segment text right after clicking, (b) group click exits focus, (c) name next to SPT logo, (d) SPT tab icon, (e) full top bar visible at 1440 px

## v0.0.4 (other leagues) — autonomous run A-D

### Phase A: back up, apply the data fix
- ✅ A1 backup: db/backup/nba_before_v0.0.4.duckdb created before the fix, same size as db/nba.duckdb at backup time (20,459,520 bytes); raw league files moved out of assets/ (answers CSV + 34 raw files to data_fix/other_league/raw_league_logos/), assets/leagues/ deleted
- ✅ A2 script: data_fix/other_league/apply_other_league_fix.py (dry run default, --apply writes, optional --db)
- ✅ A3 dry run reconciles with PLAN: 34 league rows to insert; per-column changes arrival_from 410 / arrival_route 278 / departure_route 964 / departure_to 897 decode exactly to the plan's final-state counts (FROM_LEAGUE 269 stays x2 cols + PREV_LEAGUE 132 x1, TO_LEAGUE 891 x2); verified independently (dev/reconcile logic) -> 401 arrival_from->league, 891 departure other_league
- ⚠ DuckDB limitation found and worked around: UPDATE of a stay row referenced by player_teamseason fails even for non-key columns, and its FK-column updates fail outright; ALTER TABLE DROP CONSTRAINT not implemented in duckdb 2.0.1. Fix script now empties player_teamseason into meta.pts_v004_save around the fix transaction and restores it in every path (real save table = crash-recoverable); also added the missing CREATE TABLE meta.data_fix_log (brief step 1). All 10 FK constraints preserved; verified on scratch copies before the real run
- ✅ A3 apply: 2549 changes on db/nba.duckdb; second --apply reports 0 changes (idempotent)
- ✅ Tester A + senior recount: other_league 34; log 2549; player_teamseason 17189 (12592 regular); FK constraints 10; PLAN A3 final-state counts exact: arrival_route other_league 269, departure_route other_league 891, arrival_from->league 401 (269 + 132 draft-route); the tester's 1077 OR-count is the union minus 83 stays that have both routes as other_league (arrived from a league and left to one) - not a discrepancy
Gate passed → continuing to Phase B.

### Phase B: show leagues in the app
- ✅ Junior B1: data.py returns other_league (34 rows); flows.py maps arrival_from/departure_to to league names and surfaces them in inflow_child (Draft branch + Else) and outflow_child (Else); branding.get_branding() adds leagues (34 entries keyed by full name, logo possibly None); guide.py adds the Other leagues section
- ✅ Junior B2: flowmap.js identify() league case (before conference check), league tiles use lg.color tint, lg.short/lg.country labels by Names toggle, null logo = plain tile; node --check exit 0
- ✅ Senior: build:css exit 0; app boots (check-app ok, 18 IDs, 4 callbacks); /_dash-layout serves the leagues in the branding store (G League entry present) and the new title
Gate passed → continuing to Phase C.

### Phase C: tests
- ✅ 6 new tests: test_data_fix.py (answers_applied over all 1886 answers; leagues_present 34 + node rows), test_flows.py (invariants_default_view with the plan's five totals, draft_child_is_league via AJ Johnson/MIL, other_is_not_empty), test_branding.py (leagues_branding 34, logos exist, only Israel None)
- ✅ invariant test passed WITHOUT being edited (its numbers came from the plan)
- ✅ re-baselined goldens (all on the allowed list): in:Free Agency per_1m 138.090 -> 152.359, pct 21.577 -> 14.971; in:Else per_1m None -> 113.911, pct None -> 6.606; in:FA children 14 -> 13
- ✅ Tester C: pytest 34 passed; node --check exit 0; check-app ok, no errors/warnings
Gate passed → continuing to Phase D.

### Phase D: notebook, README
- ✅ notebook 03: new final section "Other leagues (v0.0.4)" (research pass + 2549 logged changes; stays-per-league counts; BOS in:Else children with league names); re-executed with 0 error cells across all notebooks
- ✅ README: other-leagues paragraph, project map entries for data_fix/other_league/ and assets/logos/leagues/, undo note (db backup), re-run apply_other_league_fix.py --apply after any reload
Gate passed → v0.0.4 complete. Final report sent to the Chief.

## v0.0.4b (stat menu, per $1M, no empty boxes) — autonomous run A-D

### Phase A: numbers
- ✅ A1: config METRICS/DEFAULT_METRIC/SALARY_FLOOR; data.py adds tot_rb/thr_pt/minutes_played; metrics.apply_metric after add_game_score; flows metric through team_window_rows/compute_flow_view + params metric/unit/unit_long/salary_floor; summarize/_sub_summary count all rows for production/rows/players, salary over salaried only, per_1m from salaried production only; build_children sorts by -production; cache passes metric through
- ✅ pytest: 21 passed, 13 failed — every failure is a production or pct golden (Phase C re-baselines); NO per_1m golden failed
- ✅ check-app ok (app starts)
Gate passed → continuing to Phase B.

### Phase B: the page
- ✅ Junior B1: under panel removed (btn-under, under-panel, close-under + callback wiring); title-row with the metric dropdown + flow span; per-1m switch between Seasons and Outflow; update_view takes metric; clientside render_map is (view, names, per1m, branding); toggle_panels now Guide-only; guide.py adds The stat menu + Per $1M: return on payroll + updated What's left out
- ✅ Junior B2: flowmap.js render_map(view, names, per1m, branding); empty groups skipped (no box/band/hub slot); side labels skipped when a side is empty; nums uses params.unit; hub unit_long; per-$1M mode shows per_1m + ratio x team with above/below classes, hides unratable boxes before the top-6 split, +k more merges salaried production, hub shows team rate; no dash ever; <0.1% and >-0.1% rules; node --check exit 0
- ✅ Junior B3: title-metric dropdown styles + pct.above/.below outside any layer, built clean
- ✅ Senior: assets/icons/panel-under.svg deleted; CSS rebuilt (exit 0); app starts (layout 200 with metric, per-1m, title-row; under-panel gone); node --check exit 0
Gate passed → continuing to Phase C.

### Phase C: tests
- ✅ 5 new tests: test_no_salary_rows_counted (Grizzlies tile 7.2, per_1m None); test_metric_totals parametrized over the 7 box-score metrics vs direct DB sums; test_params_metric; test_cache_metric (different metrics = different cache entries); test_layout metric + per-1m ids, under-panel ids removed and asserted absent
- ✅ invariant test updated to the plan's new totals (team 24,449.6; FA+Other in 5,361.3; out sum 10,396.3; Draft and NBA-in unchanged)
- ✅ re-baselined goldens are production/pct only (12 pct values + the invariants); NO per_1m golden was edited
- ✅ Tester C: pytest 44 passed; node --check exit 0; check-app ok, 18 IDs, 4 callbacks, HTTP 200, no errors/warnings
Gate passed → continuing to Phase D.

### Phase D: notebooks, README
- ✅ notebook 02: new section 'Reading per $1M: a return on that slice of payroll' (live per_1m + ratio per inflow group, the reading, the $500K guard); re-executed, 0 error cells across all notebooks
- ✅ notebook 03: new section 'Stat menu and unsalaried rows (v0.0.4b)' (8 metrics, unsalaried rows count in totals/% but not per $1M with the live Grizzlies example, empty groups hidden)
- ✅ README: v0.0.4b (stat menu, per $1M switch, $500K guard, no-salary rule); no under-panel mentions remain
Gate passed → v0.0.4b complete. Final report sent to the Chief.

### Fix v0.0.4b-a (per-$1M line spills out of its box)
- ✅ assets/flowmap.js nums(): the per-$1M label is now '<n>/$1M' (was '<n> per $1M'), so the longest line is ~21 monospace chars and fits; ratio text and the hub's 'per $1M · team rate' unchanged
- ✅ src/input.css: .node .nums is nowrap (gap-2.5 → gap-2 + whitespace-nowrap) and .node .nums > span { flex: none; } added in the layer; CSS rebuilt (tailwind 4.3.5, exit 0)
- ✅ src/input.css: .pct.above is now bold black (color-ink, weight 700) instead of team green; .pct.below unchanged (grey, normal)
- ✅ node --check exit 0; pytest 44 passed
- ⏭ the Chief refreshes, turns per $1M on, and checks the flagged boxes (Celtics left Free Agency and the 3-digit-team-rate view: left FA 376.3 … 3.7×, left Other 369.3 … 3.6×, right FA 189.6 … 1.9×, right Other 209.4 … 2.1×, plus opened groups with big values): numbers on one line inside the box, above-team bold black not green

### Fix v0.0.4b-b (kept · left caption under the team box)
- ✅ assets/flowmap.js: hub caption div.hubnote created in render() when for-team + per-$1M-off + not focus + team production > 0; left = sum of ALL outflow groups' production / team production x 100 (data, not drawn subset), kept = 100 - left, one decimal; innerHTML '<span class=v>kept</span> · <span class=lbl>left</span>' format; .hubnote added to the cleanup selector; frame loop positions it at (X, Y + h/2 + 14) so it drifts with the hub
- ✅ src/input.css: .hubnote / .hubnote .v / .hubnote .lbl in @layer components; CSS rebuilt (exit 0, .hubnote compiled)
- ✅ guide.py: Kept · left section with the portfolio analogy
- ✅ notebook 03: 'Kept vs left' section (definition + live kept/left for production and minutes from cached_flow_view + rotation-continuity note); re-executed, 0 error cells
- ✅ numbers verified server-side: minutes 58.2% kept / 41.8% left (matches the PM's 24,818 of 59,388); production 57.5% / 42.5%
- ✅ node --check exit 0; pytest 44 passed
- ⏭ the Chief refreshes and confirms: minutes Celtics shows '58.2% kept · 41.8% left' floating under the team box and drifting with it; it disappears in for-next-team mode, with per $1M on, and in focus mode; the Guide has the Kept · left section

## FIX v0.0.4b-c (remove Compare seasons, restore layout, hide Top 3 in per $1M, stress test)

### Phase 1: build
- ✅ G1 Part 1: HEAD and origin/main both 8f743ec; diff 5e19ee4..HEAD touches only the four expected files; five files restored from f0de3d9 (unstaged); git diff f0de3d9 on the five prints nothing (senior-confirmed)
- ✅ J1: salaries_terminal/comparison.py deleted; assets/season-comparison.css deleted after copying its three header .dash-dropdown-content rules verbatim into the un-layered Dash 4 overrides block of src/input.css (with the required comment); CSS rebuilt; flowmap.js hub Top 3 (hasTopThreeShare + top_players) wrapped in if (!_per1mMode); guide.py Top 3 paragraph replaced; README Compare-seasons mentions removed (plus two table rows J1 flagged, fixed by the senior)
- ✅ Gate 1: grep compar|season-preview over salaries_terminal, src, tests, assets JS/CSS, README = 1 hit only (the legit 'map compares each group's rate'); build:css exit 0; node --check exit 0; pytest 47 passed; import app -> ok
Gate passed → continuing to Phase 2.
