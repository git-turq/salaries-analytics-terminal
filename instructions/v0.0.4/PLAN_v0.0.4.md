# PLAN v0.0.4: other leagues (data fix + map)

## What the Chief and the PM already prepared (don't redo)

| Item | Where | Notes |
|---|---|---|
| Researched answers | `assets/leagues/other_league_answers.csv` | 1,886 rows, one per question; already validated by the PM: every code is allowed, and no league or team code is missing. **All confidences (high and medium) are applied**, by the Chief's decision |
| Questions it answers | `data_fix/other_league/other_league_questions.csv` | gives each `question_id` its `stay_id` and `question_type` |
| Answer key | `data_fix/other_league/other_league_key.csv` | what each code does to the database; league codes with **fixed `node_id`s 31–64** |
| League logos, cleaned | `assets/logos/leagues/<CODE>.png` or `.svg` | 33 logos. **ISBL (Israel) has none**: draw that tile without a logo |
| League branding | `salaries_terminal/branding/league_branding.json` | `{CODE: {name, node_id, short, country, color, logo}}` for 34 leagues |
| Raw originals | `assets/leagues/` | the Chief's downloads. Phase A moves them out of `assets/` |

One answer uses `league_code = OTHER` with `league_detail = "Greek A2 Basket League"`. **Treat it as `GBL`**: it's Greece's second division, the same way `LEB` covers Spain's lower divisions.

---

## Phase A: back up, then apply the data fix (1 builder, then the Senior runs it, then 1 tester)

### A1. Senior: housekeeping and backup (before the junior)
1. Stop the app if it's running.
2. Back up the database: `Copy-Item db\nba.duckdb db\backup\nba_before_v0.0.4.duckdb` (create `db\backup\` first). Confirm both files are the same size.
3. Move the raw files out of the web folder:
   - `assets\leagues\other_league_answers.csv` → `data_fix\other_league\other_league_answers.csv`;
   - the rest of `assets\leagues\` → `data_fix\other_league\raw_league_logos\`.

   Then delete the empty `assets\leagues\` folder. Dash serves everything in `assets/`, so it should hold only what the page uses.

### A2. Junior F1: the fix script (builder)
> **Junior brief F1**
> You own: `data_fix/other_league/apply_other_league_fix.py` (new).
> Write a one-time, **re-runnable** script: `uv run python data_fix/other_league/apply_other_league_fix.py` does a **dry run** (prints what it would do, changes nothing); adding `--apply` writes. Optional `--db` defaults to `db/nba.duckdb`.
> **Inputs:** `other_league_answers.csv`, `other_league_questions.csv` and `other_league_key.csv`, all in `data_fix/other_league/`. Read them with `encoding="utf-8-sig"`. Join answers to questions on `question_id` to get `stay_id` and `question_type`.
> **What it does (with `--apply`, in one transaction):**
> 1. `CREATE TABLE IF NOT EXISTS meta.data_fix_log (fix_name TEXT, question_id TEXT, stay_id INTEGER, field TEXT, old_value TEXT, new_value TEXT, applied_at TIMESTAMP)`.
> 2. For every `kind = LEAGUE` row in the key **except `OTHER`**: if it's missing, insert `node(node_id, 'league')` and then `other_league(league_id = code, node_id, league_name = name)`. Node first; the foreign keys require that order.
> 3. For each answer, work out the target values from this table, using `league_code` → that league's `node_id` (`OTHER` is treated as `GBL`) and `team_code` → `team.node_id`:
>
> | question_type | code | arrival_route | arrival_from | departure_route | departure_to |
> |---|---|---|---|---|---|
> | ARRIVAL | FROM_LEAGUE | `other_league` | league node | — | — |
> | ARRIVAL | FROM_COLLEGE | `free_agency` | NULL | — | — |
> | ARRIVAL | FROM_NBA_TEAM | `free_agency` | team node | — | — |
> | ARRIVAL | COMEBACK | NULL | NULL | — | — |
> | DEPARTURE | TO_LEAGUE | — | — | `other_league` | league node |
> | DEPARTURE | RETIRED | — | — | `retirement` | NULL |
> | DEPARTURE | TO_NBA_TEAM | — | — | `free_agency` | team node |
> | DRAFT_PREV | PREV_LEAGUE | (stays `draft`) | league node | — | — |
> | any | KEEP / NO_LEAGUE / UNKNOWN | no change | | | |
>
> ("—" means don't touch that column.)
> 4. For each column whose current value differs from the target: `UPDATE stay SET <col> = ? WHERE stay_id = ?`, and write one `meta.data_fix_log` row with `fix_name = 'other_league_v0.0.4'`.
> 5. Print a summary: league rows inserted, then changes per code and per column, then the total. On a **second** `--apply`, everything must be 0.
> **Dry run** prints the same summary without writing.
> If DuckDB raises an error on the `UPDATE`, re-raise it with the stay_id. Don't work around it silently.

### A3. Senior: run it
1. Run the dry run. The summary must show:
   - **34** league rows to insert (or 0 if they already exist);
   - after the fix, **401** stays with `arrival_from` pointing at a league (269 FROM_LEAGUE + 132 PREV_LEAGUE);
   - **891** stays with `departure_route = 'other_league'`.

   Small differences are possible only if two answers touch the same stay and column. Explain any in BUILD_LOG.
2. `--apply`, then `--apply` again: the second run must report 0 changes.

### A4. Tester A
> **Tester brief A**
> Don't edit anything. Run, and paste the last lines of each:
> - `uv run python -c "import duckdb; c=duckdb.connect('db/nba.duckdb',read_only=True); print(c.execute('select count(*) from other_league').fetchone(), c.execute(\"select count(*) from stay where arrival_route='other_league' or departure_route='other_league'\").fetchone(), c.execute(\"select count(*) from meta.data_fix_log where fix_name='other_league_v0.0.4'\").fetchone())"`
> - Confirm that `db\backup\nba_before_v0.0.4.duckdb` exists.

**Gate A:** backup exists; the dry-run numbers match A3; the second apply reports 0 changes; 34 rows in `other_league`.

---

## Phase B: show leagues in the app (2 builders in parallel)

### Junior B1: Python side (builder)
> **Junior brief B1**
> You own: `salaries_terminal/data.py`, `salaries_terminal/flows.py`, `salaries_terminal/branding.py`, `salaries_terminal/guide.py`.
> 1. **data.py:** `load_tables()` also returns `"other_league"`: `SELECT league_id, node_id, league_name FROM other_league`.
> 2. **flows.py**, `team_window_rows`: build `league_name_map = dict(zip(other_league.node_id, other_league.league_name))`, then add `rows["arrival_from_league"] = rows["arrival_from"].map(league_name_map)` and the same for `departure_to` → `departure_to_league`.
> 3. **flows.py**, `inflow_child`:
>    - in the Draft branch, return `row["arrival_from_league"]` when it isn't null, otherwise the conference label as today;
>    - in the Else branch, for `route == "other_league"`, return `row["arrival_from_league"]`, or "Other league" if it's null.
>
>    `outflow_child`, Else branch: for `route == "other_league"`, return `row["departure_to_league"]`, or "Other league".
>
>    **Change no grouping rule and no number.** `inflow_group` and `outflow_group` stay exactly as they are; other_league already goes to "Else" (shown as "Other").
> 4. **branding.py**, `get_branding()`: add `"leagues"`, keyed by the league's **full name** (because that's the child label), built from `branding/league_branding.json`: `{name: {"code", "short", "country", "color", "logo"}}`, with `logo` possibly `None`.
> 5. **guide.py:** add a section `html.H3("Other leagues")` with one paragraph:
>    > "Other" on the came-from side now includes players who arrived from leagues outside the NBA (the G League, Europe, China, Australia…). On the went-to side it includes players who left for them. Draft can show the pro league a player came from before the draft. These moves come from a one-time research pass done for this project. Treat any single move as a best estimate.
>
>    Also change the "What's left out" wording so it no longer suggests other leagues are missing.

### Junior B2: the map script (builder)
> **Junior brief B2**
> You own: `assets/flowmap.js`.
> 1. In `identify(c)`, after the team check and **before** the conference check, add the league case:
>    `var lg = _branding.leagues && _branding.leagues[label]; if (lg) return { type: "league", lg: lg, strong: lg.color, tint: lg.color, logo: lg.logo };`
> 2. Where tiles are drawn, give leagues the **same look as conference tiles**: the tile tinted with `lg.color`, and the logo if `lg.logo` isn't null.
>    - **Names = Full:** the small line (the `city` class) shows `lg.country` and the big line (`nm`) shows `lg.short`.
>    - **Names = Nickname:** only `lg.short`.
>    - No logo (Israel): no `<img>`, and the text starts at the left edge as on plain tiles.
> 3. Use only class names that already exist (`tile`, `logo`, `city`, `nm`…). Don't add new ones.
> 4. `uv run node --check assets/flowmap.js`.

**Senior after B:** `uv run npm run build:css` (no new classes are expected, but rebuild anyway), then start the app once and make sure it starts. **Gate B:** both juniors report green; the app starts; `node --check` passes.

---

## Phase C: tests (1 builder, then 1 tester; the whole list, keep it light)

Moving players from "no previous team" or "retired" to a league **changes which group or child they sit in, but never their numbers**. So most old goldens hold, and the tests check the totals that must not change.

> **Junior brief C1**
> You own: `tests/test_flows.py`, `tests/test_branding.py`, `tests/test_data_fix.py` (new).
> **New tests (6):**
> 1. `test_data_fix.py::test_answers_applied`: for every row of `other_league_answers.csv`, the stay in the DB matches the target in PLAN §A2's table (read-only connection). One loop, one assert message listing the first 5 mismatches.
> 2. `test_data_fix.py::test_leagues_present`: `other_league` has 34 rows, and every one has a `node` row with `node_type = 'league'`.
> 3. `test_flows.py::test_invariants_default_view`: for BOS, 2023-24 → 2025-26, separate FA on, For team:
>    - team production ≈ **24,340.1**;
>    - Draft ≈ **10,418.7**;
>    - NBA (in) ≈ **8,669.6**;
>    - **Free Agency (in) + Other (in) ≈ 5,251.9** (their old combined total);
>    - **Free Agency (out) + NBA (out) + Other (out) ≈ 10,286.8**.
>
>    Use ±0.5 tolerance on each.
> 4. `test_flows.py::test_draft_child_is_league`: for MIL, 2023-24 → 2025-26, the `in:Draft` children include "National Basketball League (Australia, incl. NZ clubs)" (AJ Johnson, question P-1061001).
> 5. `test_branding.py::test_leagues_branding`: `get_branding()["leagues"]` has 34 entries; every non-None logo file exists; only "Israeli Basketball Premier League" has `None`.
> 6. `test_flows.py::test_other_is_not_empty`: BOS default view: `in:Else` production > 0.
>
> **Re-baseline the old goldens that are expected to move.** Run `uv run pytest -q`. If an old v0.0.1 golden fails, update its expected value **only if** it's one of these:
> - in:Free Agency;
> - in:Else;
> - Draft **children**;
> - Free Agency children counts;
> - separate-FA-off in:NBA or in:Else;
> - out:Free Agency;
> - out:Else.
>
> Write `old → new` for each one in your report. Any other failing golden is a bug: **don't** edit it; report it.

> **Tester brief C**
> Don't edit anything. Run `uv run pytest -q`, `uv run node --check assets/flowmap.js` and `uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py`. Paste the last lines of each.

**Gate C:** all tests pass; the invariant test passed **without** being edited; every re-baselined golden is on the allowed list.

---

## Phase D: notebook, README, report (Senior, or 1 writer)

1. **Notebook 03** (`dev/make_notebook_03.py` → re-execute): add a short final section, "Other leagues (v0.0.4)":
   - one markdown cell explaining the research pass and the data fix;
   - one code cell showing the counts of stays per league (`other_league` joined to `stay`);
   - one code cell listing the BOS default view's `in:Else` children.

   Execute: `uv run jupyter nbconvert --to notebook --execute --inplace notebooks/03_inflows_and_outflows.ipynb`.
2. **README:**
   - one paragraph on other leagues;
   - one line in the project map for `data_fix/other_league/` and `assets/logos/leagues/`;
   - the undo note: "to undo the data fix, stop the app and copy `db\backup\nba_before_v0.0.4.duckdb` back over `db\nba.duckdb`";
   - **re-running part 1's loader would wipe this fix**, so re-run `apply_other_league_fix.py --apply` after any reload.
3. **Final report** (template in START_HERE). Include this **browser checklist for the Chief**:
   - (a) Celtics default view: open **Other** on the left. It's no longer empty and shows league tiles (e.g. G League) with logos.
   - (b) Open **Other** on the right: league tiles appear next to "Retired".
   - (c) Bucks, open **Draft**: an "NBL · Australia" tile with its logo.
   - (d) Names → Nickname: league tiles show only the short name ("CBA", "Liga ACB").
   - (e) A team with an Israel move shows a plain tinted tile with no logo, and nothing looks broken.
   - (f) The Guide has the "Other leagues" section.

**Gate D:** the notebook executes with no errors; README updated; report sent.
