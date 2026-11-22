# Phase 5: Light final check, README, hand-off (2 parallel testers + Senior)

**Needs:** Phases 0–4 done.
**Produces:** a short verified report, a `README.md` the Chief can follow, and the final commit.
**Budget:** about an hour in total. This is a pilot. Do not add new tests or tooling.

```
 Senior ──┬── Junior V1: automated checks ──┬── Senior: fix (if needed), README, commit, final report
          └── Junior V2: browser walk-through ┘
```

---

## Junior brief V1: automated checks

> **You own:** nothing. Read-only; you run commands and report.
> Run, from the project folder:
> ```
> uv sync
> uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py doctor
> uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py
> uv run pytest -q
> ```
> Then confirm the database was never modified: `git status db/` shows no change, and no `.wal` file sits next to `db/nba.duckdb`.
> Then search the code for forbidden things and list any hits:
> - `python ` or `pip ` calls in docs or scripts that bypass `uv`;
> - `read_only=False` or any `CREATE`/`INSERT`/`UPDATE` against the DB;
> - tooltips;
> - anything placed inside `side-panel` or `under-panel`.
>
> Report each command's last lines and ✓/✗.

## Junior brief V2: browser walk-through

> **You own:** nothing (screenshots may go in `docs/screenshots/`).
> Start the app with `uv run app.py`, open http://127.0.0.1:8050 at **1440×900**, then do it again at **1280×800**.
>
> | # | Check | Expected |
> |---|---|---|
> | 1 | First load | Title "Salaries Analytics Terminal". Celtics, 2023-24 → 2025-26, "Per $1M", "For team", free agency checked. Team node "Boston Celtics / 42.1 per $1M". "4 player-seasons left out (no salary)". |
> | 2 | Layout | Map + controls top-left, empty under panel below, empty side panel on the right. **No page scrollbar.** Nothing overlaps or is cut off. |
> | 3 | Look | Light, minimalist, pastel nodes (Draft green, NBA lavender, Free Agency peach, Else grey, team blue). Line thickness differs by value. |
> | 4 | Drift | Nodes move gently. Nodes can't be dragged. The map can't be zoomed with the mouse wheel. |
> | 5 | Mode "% of team" | Group labels show %, team still per $1M. Inflow % values add up to about 100. |
> | 6 | Uncheck free agency | Free Agency nodes disappear on both sides. |
> | 7 | Expand inflow NBA (with free agency unchecked) | Children show Direct/Agents lines. |
> | 8 | Re-check free agency, expand inflow Draft, then 🔍 | Focus view with conference children and the "→ Boston Celtics" ghost. Back returns. |
> | 9 | Team → Los Angeles Lakers, window 2024-25 → 2024-25 | The map redraws with Lakers numbers. No errors. |
> | 10 | Start 2025-26, end 2023-24 | Both selects show the error. The map stays. |
> | 11 | "For next team" | Outflow numbers change. Outflow Else shows "—". |
> | 12 | Browser console after all of the above | No errors (warnings are OK; list them). |
>
> Report ✓/✗ for each and attach screenshots of 1, 7 and 8.

---

## Senior: fix, document, close

1. Fix anything V1/V2 found that breaks the SPEC. Small fixes yourself; re-run the failing check after each fix.
2. **Write `README.md`** (replace the empty one). Audience: the Chief, on Windows, in PowerShell.
   - **What this is:** two sentences.
   - **Run it:**
     ```powershell
     uv sync
     ```
     ```powershell
     uv run app.py
     ```
     then open http://127.0.0.1:8050 (stop with Ctrl+C).
   - **What you're looking at:** the panels, each control, and what one number means ("Draft 37.0 per $1M = for every $1M the Celtics paid players they drafted, those players produced 37 Game Score points over the season").
   - **Clicking:** expand, 🔍 focus, Back.
   - **Notebooks:** the reading order, and that they open in VS Code with outputs already shown. To re-run them:
     ```powershell
     uv run jupyter nbconvert --to notebook --execute --inplace notebooks/01_database_tour.ipynb
     ```
   - **Tests:**
     ```powershell
     uv run pytest -q
     ```
   - **Known limitations:** tiny salaries inflate per $1M; negative values possible; no other-league data; regular season only; Game Score only; the side and under panels are empty on purpose.
   - **Project map:** one line per file in `salaries_terminal/`.
3. Final BUILD_LOG entry: a summary of all phases, the checks and their results, and anything left open.
4. Commit `v0.0.1: pilot complete` (Git rule from `00_START_HERE.md`).
5. **Final report to the Chief:** the phase report template, plus a list of **decisions or questions for v0.0.2** that came up during the build. Don't act on them.

## Done when

- V1 is all ✓;
- V2's 12 checks are all ✓ at both sizes;
- the README is written;
- the final report is sent.
