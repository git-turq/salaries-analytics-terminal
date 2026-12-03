# FIX v0.0.4b-c: remove Compare seasons, restore the original layout, hide the Top 3 in per $1M mode, stress test

**To:** the Senior Software Engineer (BUILDER). The project is **due today; this is the final version.** Output-limit rules as before (writes of at most ~150 lines, short reports). `uv` only.

**Git:** a dedicated **git junior (G1)** does all git work: the restore first, a report at the end (briefs below). No one else runs git except read-only `git status` / `git diff`. **Nobody commits or pushes.** Leave everything uncommitted; the Chief reviews, commits and pushes personally.

**Order:** G1 Part 1 → J1 (Phase 1) → J2 (Phase 2) → G1 Part 2 → final report.

## What the Chief decided
1. **Remove the Compare seasons screen entirely.**
2. **Restore the page layout from before it.** Commit `5e19ee4` rebuilt the page so a table could swap in for the map:
   - the title moved into its own strip;
   - the page became a flex column under `season-preview*` classes;
   - the map's fitting math changed.

   The git junior restores those five files to `f0de3d9`, the commit before it, which also has the Top 3 in the hub. The "production ▾ flow" title floats over the map again, as in the approved R3 design.
3. **Top 3 in the team (hub) box only when per $1M is off.**
4. **Tougher testing than before.** Earlier versions kept testing light. Now, **after everything is built**, try to find where the app breaks: edge cases, odd teams and seasons, bad inputs (Phase 2).

## Phase 1: build

### 1. Restore (git junior G1, Part 1)
Run G1 Part 1 (brief below) first. Then confirm: `git diff f0de3d9 -- salaries_terminal/layout.py salaries_terminal/callbacks.py assets/flowmap.js salaries_terminal/guide.py tests/test_layout.py` prints nothing. If it prints anything, **stop and ask**.

### 2. Delete the comparison files
- Delete `salaries_terminal/comparison.py`.
- Delete `assets/season-comparison.css`, but **first** copy out the dropdown fix (step 3).
- **Leave `salaries_terminal/flows.py` alone.** `summarize_team` came from the same commit, but `compute_flow_view` uses it now.

### 3. Keep the dropdown search fix
`assets/season-comparison.css` has three `header .dash-dropdown-content …` rules that keep the Team and Season lists scrolling while you search.
- Copy them **exactly** to the end of the "Dash 4 overrides" section in `src/input.css`. That section is un-layered, and the rules must stay **outside** any `@layer`.
- Put this comment above them: `/* Dropdown search: keep the search box fixed and let the option list scroll. */`
- Run `uv run npm run build:css`.

### 4. `assets/flowmap.js`: Top 3 only when per $1M is off
In `render()`, in the `n.kind === "hub"` branch, wrap the **whole** Top 3 part in `if (!_per1mMode) { … }`: the `hasTopThreeShare` block and the `top_players` block. Nothing else changes.

### 5. `salaries_terminal/guide.py`
In "Top 3 players and share", replace the paragraph that starts "Top 3 uses raw stat totals even when per $1M is on." with:
> A larger share means more of the selected stat came from three players. The list and share are hidden when per $1M is on: they measure output, not return on salary. If the team total is zero or negative, the share isn't shown.

### 6. `README.md`
Search it for "ompar" and remove every Compare-seasons mention:
- the intro "separate season comparison view" phrase (end the sentence after "top contributors.");
- the "Use **Compare seasons** …" sentence;
- the `### Compare seasons` section;
- "The season comparison displays …";
- the `assets/season-comparison.css` file-table row.

In the Top 3 section, change "including when the map is in per-$1M mode" to "and are hidden in per-$1M mode".

**Gate 1:**
- `grep -rn -i "compar\|season-preview" salaries_terminal assets/*.js assets/*.css src tests README.md` shows only unrelated hits (for example "compares each group's rate");
- `uv run npm run build:css`, `uv run node --check assets/flowmap.js` and `uv run pytest -q` all pass;
- `uv run python -c "from app import app; print('ok')"` prints ok.

Write Gate 1 in BUILD_LOG.

## Phase 2: stress test (find where it breaks)
**Budget: about 20 minutes in total** (writing, running and fixing). `tests/test_stress.py` must run in **under 5 minutes**. Measured on this machine: one season takes ~0.8 s, and the full 22-season range in "for next team" takes ~3.6 s.

**Goal:** catch the edge cases. Each failure is either a real bug or a wrong assumption in the test, so look at the numbers before deciding which.

Write **`tests/test_stress.py`**. Call `compute_flow_view(load_tables(), …)` directly, which skips the cache. Use these facts:
- seasons run **2004-05 → 2025-26** (22 seasons);
- there are 30 `team_id`s;
- the metrics are the keys of `METRICS` in `salaries_terminal/config.py`;
- the outflow bases are `"For team"` and `"For next team"`.

### A. One invariant checker, used by every sweep
Write `check_view(view)` and assert all of the following:
1. **No NaN or inf anywhere.** `json.dumps(view, allow_nan=False)` succeeds. That catches NaN at any depth and proves the view can be serialized.
2. **Inflow is a full split of the team.**
   - Σ `inflow[*].production` ≈ `team.production` (tolerance 1e-6 × max(1, |team|));
   - when team production > 0, Σ `inflow[*].pct` ≈ 100 (±0.05).
3. **Children add up.** For every group with children, Σ `children[*].production` ≈ the group's `production`. Recurse if a child has its own children.
4. **Per $1M is clean.**
   - `per_1m` is None exactly when `salary` is 0;
   - otherwise it's finite;
   - `salary` ≥ 0 everywhere.
5. **Top 3 is sane.**
   - `len(team.top_players)` ≤ 3, every name is a non-empty string, and productions are in descending order;
   - when team production > 0 **and** the metric isn't `production`, `top_three_share_pct` is in [0, 100] (Game Score can be negative, so skip that check for `production`).
6. **Kept/left is sane.** In "For team" mode, with a metric other than `production` and team production > 0: Σ `outflow[*].production` ≤ `team.production` + tolerance. Departures are a subset of the team's own rows.
7. **Keys are unique:** every `key` in the view, groups and children, appears once.
8. **Params echo the inputs:** start, end, metric, outflow_basis, separate_fa.

### B. Sweeps
Use `pytest.mark.parametrize` so each failure names its case:
- **All 30 teams**, production, `2023-24 → 2025-26`, separate FA on, **both bases** (60 cases).
- **Every metric**, BOS, default range, separate FA **on and off**, **both bases** (32 cases).
- **Edge seasons:** all 30 teams in **2004-05 → 2004-05** and in **2025-26 → 2025-26**, "For team" (60 cases). The first and last seasons have no "before" or "after" data, which is where window logic usually breaks.
- **Relocated and renamed franchises**, full range **2004-05 → 2025-26**, "For next team", production: `BRK`, `CHO`, `NOP`, `OKC`, `MEM` (5 cases).

### C. Through the real app (HTTP), not just Python
Use Flask's test client: `client = app.server.test_client()` (`from app import app`).
- `GET /`, `GET /_dash-layout` and `GET /_dash-dependencies` all return 200.
- **POST to the main callback:** `/_dash-update-component`, for `update_view`, with the payload below. If Dash rejects it, copy the exact `output` string from `/_dash-dependencies`.
  ```json
  {"output": "..flow-view.data...season-start.className...season-end.className..",
   "outputs": [{"id": "flow-view", "property": "data"},
               {"id": "season-start", "property": "className"},
               {"id": "season-end", "property": "className"}],
   "inputs": [{"id": "team", "property": "value", "value": "BOS"},
              {"id": "season-start", "property": "value", "value": "2023-24"},
              {"id": "season-end", "property": "value", "value": "2025-26"},
              {"id": "separate-fa", "property": "value", "value": ["on"]},
              {"id": "outflow-basis", "property": "value", "value": "For team"},
              {"id": "metric", "property": "value", "value": "production"}],
   "changedPropIds": ["team.value"], "state": []}
  ```
  Cases:
  1. **Normal:** 200, and the returned view passes `check_view`.
  2. **Reversed seasons** (start `2025-26`, end `2023-24`): 200 or 204, both season classNames are `"season-error"`, and no crash.
  3. **Team `None`:** must not return 500.
  4. **Separate FA `[]`:** passes `check_view`.

### D. Speed and cache
- The full range `2004-05 → 2025-26`, LAL, "For next team", production, finishes in **< 10 s**.
- `cached_flow_view` with the same arguments twice: the second call takes **< 0.05 s**.

### When something fails
- **Small, local bug** (about 20 lines or less, one file, no golden number changes): fix it, and add one line to BUILD_LOG: what broke, the case, the fix.
  - Example: team `None` crashing `update_view`. Add an early `if not team: return no_update, "", ""`.
- **Bigger, or it would change any existing golden number:** don't fix it. Mark that case `pytest.mark.xfail(reason="…")` and list it in the report for the Chief.
- **The test's assumption was wrong** (for example, a real data quirk): fix the test, and say why in one comment line.
- **Never** loosen an existing test in `test_flows.py` or the other test files.

**Gate 2:**
- `uv run pytest -q --durations=5` passes (xfails allowed, each with a reason);
- `tests/test_stress.py` runs in < 5 minutes.

Write Gate 2 in BUILD_LOG, plus every bug found, one line each.

## Juniors
> **Junior brief G1 (git only)**
> You do **only** git. Never edit a file by hand. Never run `add`, `commit`, `push`, `reset`, `rebase`, `stash`, `merge`, or create/switch/delete branches.
>
> **Part 1: restore (before anything else).**
> 1. Run `git rev-parse --short HEAD` and `git rev-parse --short origin/main` (one at a time). Both should be `8f743ec`. If they differ, **stop and report**.
> 2. Run `git diff --stat 5e19ee4 HEAD`. It must list only `Launch-Season-Preview.cmd`, `README.md`, `main.py` and `pyproject.toml`. If any of the five files below appears, **stop and report**.
> 3. **Already done?** Run `git diff f0de3d9 -- salaries_terminal/layout.py salaries_terminal/callbacks.py assets/flowmap.js salaries_terminal/guide.py tests/test_layout.py`.
>    - If it prints nothing, the restore is already in place (the PM did it on 2026-12-03). Skip to step 5.
>    - Otherwise, check `git status --short`. If any tracked file **other than** those five is modified, **stop and report**.
> 4. Restore:
>    `git checkout f0de3d9 -- salaries_terminal/layout.py salaries_terminal/callbacks.py assets/flowmap.js salaries_terminal/guide.py tests/test_layout.py`
>    Then `git restore --staged -- salaries_terminal/layout.py salaries_terminal/callbacks.py assets/flowmap.js salaries_terminal/guide.py tests/test_layout.py`, so the changes stay unstaged (`git checkout <commit> -- file` stages them).
> 5. Verify: the step 3 diff prints nothing, and `git status --short` shows the five as ` M`. Report "Part 1 done" and the status lines.
>
> **Part 2: report (after J2 finishes).** Don't stage or commit anything.
> 1. Run `git status --short` and `git diff --stat`. **Flag** anything unexpected, especially `db/`, `node_modules/`, `.venv/`, `__pycache__/` or any `.duckdb` file.
> 2. Run `git fetch origin`, then `git rev-parse --short origin/main`. If it's no longer `8f743ec`, someone pushed to `main` today: tell the Chief before they push.
> 3. Report steps 1–2 in under 15 lines.

> **Junior brief J1 (builder, Phase 1)**
> Apply Phase 1 steps 1–6 of `instructions/v0.0.4b/FIX_v0.0.4b-c.md` exactly; change nothing else. You own: `salaries_terminal/comparison.py` (delete), `assets/season-comparison.css` (delete after copying), `src/input.css`, `assets/flowmap.js`, `salaries_terminal/guide.py`, `README.md`. Report the Gate 1 command outputs (last 3 lines each). No git except `git diff` / `git status`.

> **Junior brief J2 (tester, Phase 2)**
> Write and run `tests/test_stress.py` per Phase 2 of `instructions/v0.0.4b/FIX_v0.0.4b-c.md`. Your job is to **find where the app breaks**. You own `tests/test_stress.py`. Apply the "When something fails" rules. For a small fix outside your file, propose the exact diff in your report and the Senior applies it. Report: pass/fail/xfail counts, the 5 slowest tests, and every bug found (case → symptom → fix or xfail). Keep it within about 20 minutes.

## Final report (one message)
```
## FIX v0.0.4b-c report: <one line>
**Gate 1:** ✅/❌   **Gate 2:** ✅/❌  (N passed, N xfailed, runtime)
**Bugs found by the stress test:** case → symptom → fixed / xfail
**Git (G1 Part 2):** <files changed, anything flagged, whether origin/main moved>
**Ready for:** the Chief's browser check; then the Chief commits and pushes (`git push origin HEAD:main`, since local `master` tracks the old `origin/master`)
```

The Chief (or the PM) then does the browser check:
- no Compare seasons button; the title floats over the map, and the map uses the full height;
- per $1M **off**: the Celtics hub shows "Top 3 share of …" and three names;
- per $1M **on**: both disappear;
- focus mode and its Back button sit correctly under the title;
- the Team dropdown still scrolls while you search.
