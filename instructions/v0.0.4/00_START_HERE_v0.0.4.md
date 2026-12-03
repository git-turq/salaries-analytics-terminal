# START HERE: v0.0.4, other leagues

**To:** the Senior Software Engineer (Kilo Code).
**From:** the Technical Project Manager, for the Chief.
**Date:** 2026-12-01.

**v0.0.4 in one line:** apply the Chief's researched player movements to the database (a one-time, scripted, logged data fix), then show the real leagues, with logos, on the map.
- *Before:* "Other" was nearly always empty, and overseas or G League moves were hidden as "no previous team" or "retired".
- *After:* e.g. "CBA · China", "G League", "Liga ACB · Spain" appear as tiles under Other and under Draft.

Read, in this order:
1. **this file**;
2. `instructions/v0.0.4/PLAN_v0.0.4.md` (what to build, phase by phase);
3. `instructions/v0.0.3/SPEC_v0.0.3.md` §5 and §8 (branding and the map script, which you'll extend).

v0.0.3 and its fixes a, b and c are assumed done. If `FIX_v0.0.3c.md` hasn't been applied yet, apply it first as its own step: it's independent of this work.

## Run it on your own
Run phases **A → D back to back**, with no check-ins. After each phase, run its gate, write one line per gate item in `docs/BUILD_LOG.md` under `## v0.0.4`, and continue.

**Stop only for:**
1. The data-fix script fails halfway, or its dry run reports anything other than what PLAN §A3 expects. Restore the backup and stop.
2. An **invariant** test fails (PLAN §C). That means a real bug, not an expected number change.
3. Anything that would need a different pinned package version.

Everything else goes in the final report as an open item.

## Rules (paste into every junior brief)
> - `uv` only: `uv run ...`. Never bare `python`, `pip`, `pytest`, `node`, `npm`. Node tools: `uv run npm run build:css`, `uv run node --check <file>`.
> - Write only the files you own; propose other changes in your report.
> - Write files in chunks of at most ~150 lines per write. Never output a whole large file in one response.
> - Keep reports short: files written, the last 3 lines of each command's output, and anything you're unsure about.
> - Tailwind class names must be whole literal strings in the source.
> - **The app must be stopped** before anything writes to `db/nba.duckdb`. DuckDB allows only one writer.

## Testing budget (the Chief has asked for this repeatedly)
**Light.** PLAN §C lists **every** test. It's about 6 new tests, plus re-baselining the old golden numbers that are *expected* to move. Don't add test frameworks, UI automation, fixtures-of-fixtures or coverage targets. Testers run checks; the Senior doesn't re-run what a tester already reported green.

There's no browser in your environment, so the **Chief does the visual check**. Put the checklist from PLAN §D in the final report.

## Git: don't
Git is paused. Use no git commands. The database backup (PLAN §A1) is the undo button.

## Final report (one message, at the end)
```
## v0.0.4 report: <one line>
**Status:** done / done with open items / stopped at Phase X (reason)
**What changed in the data (plain words):** N stays updated; M now point to a league; top leagues: ...
**What you'll see now:** ...
**How to run:** uv run npm run build:css  →  uv run app.py
**Gates:** A ✅ B ✅ C ✅ D ✅
**Golden numbers that moved (expected):** <test> old → new   (one line each)
**Please check in the browser:** <PLAN §D checklist>
**Open items:** ...
```
