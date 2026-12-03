# PLAN v0.0.4b: stat menu, per $1M, no empty boxes

## The Chief's decisions (don't re-open them)
- **Stat menu, in the title**, lowercase: `production`, `points`, `rebounds`, `assists`, `steals`, `blocks`, `3-pointers`, `minutes`.
  - "production" = Game Score × games (production points).
  - The other seven are box-score totals = per-game average × games, in their own units. They are **not** production points.
- **Normal view stays** "number + % of team".
- **A "per $1M" switch, in the top bar after Seasons and before Outflow:** shows each box's per-$1M value and how it compares with the team's rate. Bands stay totals.
- **Tiny-salary guard** in per $1M mode: boxes that can't be rated are **hidden**, not dashed. Comparison is against the **team only**, with no league benchmark.
- **Never a "—" on screen, and no empty groups.** A group or tile appears only if real player-seasons are behind it. A real zero (e.g. 0 blocks) shows as "0", and a tiny share shows as "<0.1%", not "0.0%". The Chief doesn't want boxes that invite "what does this mean?" questions without carrying real information.
- **Under panel removed.**
- Box and tile names stay UPPERCASE, as now. "Lowercase" applies to the title menu.

---

## Phase A: numbers (1 builder)

> **Junior brief A1**
> You own: `salaries_terminal/config.py`, `data.py`, `metrics.py`, `flows.py`, `cache.py`.
> 1. **config.py:** add
>    ```python
>    DEFAULT_METRIC = "production"
>    SALARY_FLOOR = 500_000          # per-$1M guard: below this total salary a box shows "—"
>    METRICS = {   # key: (stat column, or None for Game Score; short unit; long unit; menu label)
>        "production": (None,             "pts", "production pts", "production"),
>        "points":     ("avg_pts",        "pts", "points",         "points"),
>        "rebounds":   ("tot_rb",         "reb", "rebounds",       "rebounds"),
>        "assists":    ("asts",           "ast", "assists",        "assists"),
>        "steals":     ("stls",           "stl", "steals",         "steals"),
>        "blocks":     ("blks",           "blk", "blocks",         "blocks"),
>        "threes":     ("thr_pt",         "3pm", "3-pointers",     "3-pointers"),
>        "minutes":    ("minutes_played", "min", "minutes",        "minutes"),
>    }
>    ```
> 2. **data.py:** add `"tot_rb"`, `"thr_pt"` and `"minutes_played"` to `STAT_COLS` (they're per-game averages, cast to float like the others).
> 3. **metrics.py:** add `apply_metric(df, metric)`. Call it after `add_game_score`.
>    - For `"production"`, leave `df["production"]` (= Game Score × games).
>    - Otherwise set `df["production"] = df[col] * df["games"]`.
>    - Docstring: *"From v0.0.4b the `production` column means 'the selected metric's season total'."*
> 4. **flows.py:**
>    - (a) `team_window_rows(..., metric=DEFAULT_METRIC)` calls `apply_metric` right after `add_game_score`. In `compute_flow_view`, also call it right after the `add_game_score(outflow_src)` line, for "For next team" mode.
>    - (b) `compute_flow_view(..., metric=DEFAULT_METRIC)` adds to `params`: `"metric"`, `"unit"` (short), `"unit_long"` and `"salary_floor": SALARY_FLOOR`.
>    - (c) **The no-salary change, in `summarize` and `_sub_summary`:**
>      - `production` = sum over **all** rows;
>      - `rows` and `players` = **all** rows;
>      - `salary` = sum of `cash_salary` over salaried rows (`has_salary`);
>      - `per_1m = per_million(<production of salaried rows only>, salary)`;
>      - `pct = percent_of(production, team_production)`;
>      - empty input → `production 0`, `rows 0`, `salary 0`, `per_1m None`, `pct None`.
>
>      **Why:** points and % now include everyone who played. Per $1M still only divides production that was actually paid for, so **no per-$1M number changes**.
>    - (d) `build_children` sorts by `-production` only. Drop the `rows == 0` rule; a child always has rows now.
>    - (e) `excluded_no_salary` stays as it is, the count of rows without salary. Its meaning is now "not in per $1M".
> 5. **cache.py:** `cached_flow_view(team_id, start, end, separate_fa, outflow_basis, metric="production")`, passing `metric` through.
> Run `uv run pytest -q`. Expect production/% goldens to fail; Phase C handles those. **Per-$1M goldens must still pass.** If one fails, fix your code; don't edit the test.

**Gate A:** every per-$1M golden passes unedited, and the app starts.

---

## Phase B: the page (3 builders in parallel)

> **Junior brief B1**
> You own: `salaries_terminal/layout.py`, `callbacks.py`, `guide.py`.
> 1. **Remove the under panel:** the `btn-under` button, the `under-panel` aside (with `close-under`), and their callback outputs and inputs. `toggle_panels` now only toggles the side panel (Guide).
> 2. **Title row:** replace the `html.H1("production flow", …)` with:
>    ```python
>    html.Div(id="title-row", className="title-metric absolute left-6 top-3.5 z-10 flex items-center gap-2.5", children=[
>        html.Div(dcc.Dropdown(id="metric", value="production", clearable=False, searchable=False,
>                              options=[{"label": v[3], "value": k} for k, v in METRICS.items()]),
>                 className="metric-wrap"),
>        html.Span("flow", className="text-[26px] font-semibold tracking-[-0.015em] text-ink"),
>    ])
>    ```
>    **The per $1M switch goes in the top bar, directly after the Seasons block and before Outflow**, styled like Separate FA:
>    ```python
>    html.Div(className="flex items-center gap-2", children=[
>        html.Span("per $1M", className="ctl-label"),
>        dcc.Checklist(id="per-1m", options=[{"label": "per $1M", "value": "on"}], value=[], className="switch-wrap"),
>    ])
>    ```
>    **Don't squeeze anything else to make room.** The Chief's screen is about 1920 px wide, and there's plenty of space. Keep the Team width and the Guide button's icon and text exactly as they are. The header's `overflow-x-auto` (from FIX_v0.0.3c) is the safety net for smaller screens.
> 3. **Callbacks:**
>    - `update_view` gets `Input("metric", "value")` and passes it to `cached_flow_view`;
>    - the clientside `render_map` gets a third input, `Input("per-1m", "value")`. Argument order: `(view, names, per1m, branding)`;
>    - `update_guide` stays as it is, apart from the content below.
> 4. **guide.py:** add two sections and update one.
>    - **"The stat menu":**
>      > "production" is production points: Game Score × games. The other choices are plain box-score totals: per-game average × games played, in their own units (pts, reb, ast, stl, blk, 3pm, min). Totals weight each player by how many games he played.
>    - **"Per $1M: return on payroll"**, use this wording:
>      > Turn on **per $1M** to see how much each box produced for every $1M it was paid. The team's own rate is the benchmark. **Above the team rate means a higher return on that slice of payroll:** each $1M bought more than the team's average dollar did. Below isn't automatically bad: stars are paid for being scarce, so a group holding max contracts often sits below the team rate. Boxes paid less than $500K in total are left out of this view, because tiny salaries make the rate meaningless. They come back when per $1M is turned off.
>    - **Update "What's left out":**
>      > Player-seasons with no recorded salary (often two-way or 10-day contracts) count in totals and % of team, but not in per $1M ({n} in this view).
> 5. Keep every existing id and class string not mentioned here.

> **Junior brief B2**
> You own: `assets/flowmap.js`.
> 1. `render_map(view, names, per1m, branding)`. `per1m` is a list: per-$1M mode is `per1m && per1m.indexOf("on") >= 0`. Redrawing for `per1m` keeps the open/focus state, as Names does.
> 2. **Hide empty boxes:**
>    - while building, skip every group with `rows === 0` (no box, no band, no hub slot);
>    - if a side has no groups left, skip its "came from"/"went to" label.
>
>    Tiles always have rows now. In normal mode **never** print "—": a production of 0 prints "0 <unit>".
> 3. **Units:**
>    - `nums()` prints `<number> <view.params.unit>` instead of the fixed "pts";
>    - the hub's unit text is `view.params.unit_long`.
> 4. **Per-$1M mode** (the bands don't change):
>    - **Each group or tile:** the first number becomes `<per_1m to 1 decimal> per $1M`. The second becomes `<ratio to 1 decimal>× team`, where `ratio = node.per_1m / view.team.per_1m`.
>      - Ratio ≥ 1 → add class `above`;
>      - ratio < 1 → class `below`;
>      - skip the ratio if the team rate is null or ≤ 0.
>    - **Guard: hide, never dash.** A group or tile can't be rated when `node.salary < view.params.salary_floor` or its `per_1m` is null. In per-$1M mode such boxes are **not drawn at all**: a group with its band and hub slot, a tile with its spoke. The Chief doesn't want any "—" on screen, ever.
>      - Leave them out **before** the top-6 / "+k more" split, so the counts only include boxes that can be rated.
>      - Switching back to normal mode shows them again.
>    - **The merged "+k more" tile:** salaried production = Σ(`per_1m_i × salary_i / 1e6`) over the hidden (rateable) children; its per $1M = that ÷ (Σ `salary_i` / 1e6).
>    - **The hub:** the big number becomes the team's per $1M, and the unit text becomes `per $1M · team rate`.
> 5. **No "0.0%" either:** in normal mode, a % above 0 but under 0.05 prints `<0.1%`. One between −0.05 and 0 prints `>-0.1%`.
> 6. Class names: only `above` and `below` are new. Write them as whole literal strings.
> 7. `uv run node --check assets/flowmap.js`.

> **Junior brief B3**
> You own: `src/input.css`.
> Add these **outside any `@layer`** (Dash's own styles aren't layered, so these must be too). They were tested in a browser by the PM:
> ```css
> /* the title doubles as the stat menu: "production ▾ flow" */
> .title-metric .dash-dropdown-wrapper { display: inline-block; width: auto; }
> .title-metric .dash-dropdown { width: auto; flex: none; background: transparent; border: 0; box-shadow: none; padding: 0;
>   font-size: 26px; font-weight: 600; letter-spacing: -0.015em; color: var(--color-ink); }
> .title-metric .dash-dropdown-trigger { gap: 6px; padding: 0; }
> .title-metric .dash-dropdown-value { border-bottom: 2px dotted var(--color-line-2); line-height: 1.15; }
> .title-metric .dash-dropdown-trigger-icon { color: var(--t-strong); width: 20px; height: 20px; }
> /* per $1M mode */
> .node .pct.above { color: var(--c-strong, var(--t-strong)); font-weight: 600; }
> .node .pct.below { color: var(--color-ink-3); font-weight: 500; }
> ```
> - If the open list's options inherit 26 px, add `.title-metric .dash-dropdown-content { font-size: 14px; font-weight: 500; }`, or whichever popup class the browser shows. Keep the options lowercase.
> - Then run `uv run npm run build:css`.

**Senior after B:**
- delete `assets/icons/panel-under.svg`;
- rebuild the CSS;
- start the app once.

**Gate B:** builders green; `node --check` passes; the app starts; check-app is OK.

---

## Phase C: tests (1 builder, then 1 tester; this is the whole list)

**Why most numbers can't move:** adding unsalaried rows only adds production to the boxes that hold them. Per $1M divides **salaried** production by salary, exactly as before. So:
- **every per-$1M golden must pass unedited;**
- only production totals and % can move.

> **Junior brief C1**
> You own: `tests/test_flows.py`, `tests/test_cache.py`, `tests/test_layout.py`.
> **New tests (5):**
> 1. `test_no_salary_rows_counted`: for BOS, default view, `in:Free Agency` child "Memphis Grizzlies" has production ≈ **7.2** (±0.2), and `per_1m` is None.
> 2. `test_metric_totals` (parametrized over the 7 box-score metrics): for BOS, 2023-24 → 2025-26, the hub `production` equals Σ(`<column>` × `games`). Compute that sum **directly** from `load_tables()["pts"]` filtered to BOS and those seasons (±0.5).
> 3. `test_params_metric`: `view["params"]` has `metric`, `unit`, `unit_long` and `salary_floor`.
> 4. `test_cache_metric`: `cached_flow_view(..., "points") is not cached_flow_view(..., "production")`.
> 5. `test_layout.py`:
>    - `REQUIRED_IDS` gains `metric` and `per-1m`;
>    - it loses `btn-under`, `close-under` and `under-panel`;
>    - add an assert that `under-panel` is **not** in the layout.
>
> **Update these, and only these:**
> - **v0.0.4's invariant test** gets the new totals:
>   - team ≈ **24,449.6**;
>   - Draft ≈ **10,418.7** (unchanged);
>   - NBA (in) ≈ **8,669.6** (unchanged);
>   - Free Agency (in) + Other (in) ≈ **5,361.3**;
>   - Free Agency (out) + NBA (out) + Other (out) ≈ **10,396.3**.
> - **Old goldens on `production` or `pct`** that now fail: update them to the new value, and report each one as `old → new`.
> - **Any failing `per_1m` golden: don't touch it.** Report it; it's a bug.

> **Tester brief C**
> Don't edit anything. Run `uv run pytest -q`, `uv run node --check assets/flowmap.js` and `uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py`. Paste the last lines of each.

**Gate C:** all tests pass; no per-$1M golden was edited; every updated golden is a production or % one.

---

## Phase D: notebooks, README, report (1 writer or the Senior)

1. **Notebook 02** (Game Score and per $1M), via `dev/make_notebook_02.py`: add a final section, **"Reading per $1M: a return on that slice of payroll"**. The Chief flagged this framing as *very important for understanding*. Include:
   - **Markdown:** per $1M above the team rate = **a higher return on that slice of payroll**. Each $1M bought more output than the team's average dollar did. Below isn't automatically bad: stars are paid for scarcity.
   - **Code:** for BOS's default view, print each inflow group's per $1M, the team's rate, and the ratio. Compute the numbers live; don't type them in.
   - **Markdown:** read the output above in those terms. Free agency well above the team rate means cheap signings punched above their cost. Draft below it means the max contracts are priced for scarcity.
   - **Markdown:** the $500K guard, and why tiny salaries make the ratio meaningless.
2. **Notebook 03:** a short section, "Stat menu and unsalaried rows (v0.0.4b)":
   - every stat is per-game × games;
   - production = Game Score × games;
   - unsalaried rows now count in totals and %, but not in per $1M. Show the Grizzlies tile before and after in words, with live numbers;
   - empty groups are hidden.
3. Execute both notebooks in place with **no errors**.
4. **README:** the stat menu, the per $1M switch, the no-salary rule. Remove every mention of the under panel.
5. **Final report**, with this **browser checklist for the Chief**:
   - (a) The title reads **"production ▾ flow"**. The menu lists the 8 lowercase choices. **assists** changes the numbers to "ast" and the hub to "assists".
   - (b) **per $1M on:** boxes show "… per $1M" and "1.3× team". Above the rate is in the team color, below is grey. The hub shows the team rate. Boxes with tiny salaries simply aren't there, and they return when the switch is off. **No "—" appears anywhere, in either mode.**
   - (c) **Bucks:** the empty left "Other" is gone. **Celtics:** open Free Agency → Grizzlies, Heat and Spurs show real numbers, not "—". **Outflow → for next team:** an empty right-side Other is gone, and no tile shows "—" (e.g. Bucks → 76ers).
   - (d) **Dallas:** the G League tile shows a number.
   - (e) The **per $1M switch sits between Seasons and Outflow**. The under-panel button is gone. Guide still reads "Guide". Nothing in the top bar is cut off on your screen.
   - (f) The Guide has "The stat menu" and "Per $1M: return on payroll".

**Gate D:** notebooks execute; README updated; report sent.
