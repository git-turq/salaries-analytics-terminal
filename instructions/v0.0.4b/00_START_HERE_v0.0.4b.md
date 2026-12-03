# START HERE: v0.0.4b, stat menu, per $1M, no empty boxes

**To:** the Senior Software Engineer (Kilo Code).
**From:** the Technical Project Manager, for the Chief.
**Date:** 2026-12-01.

v0.0.4 is done (see `docs/BUILD_LOG.md`). v0.0.4b builds on it. Read:
1. this file;
2. `instructions/v0.0.4b/PLAN_v0.0.4b.md`;
3. `instructions/v0.0.3/SPEC_v0.0.3.md` §6–§9, for the page, callbacks, map script and styles you'll change.

**In plain words, what the Chief gets:**
1. **The title becomes the stat menu:** "production ▾ flow" → "assists ▾ flow", "minutes ▾ flow", and so on. Everything is lowercase.
2. **A "per $1M" switch in the top bar, between Seasons and Outflow.** Each box then shows its *return on that slice of payroll* compared with the team's rate.
3. **No more "—" boxes and no empty groups.** Player-seasons without a recorded salary now count in points and %. They're left out only of per $1M.
4. **The under panel is removed.**

## Run it on your own
Phases **A → D**, back to back, with no check-ins. After each phase, write its gate in `docs/BUILD_LOG.md` under `## v0.0.4b` (one line per item) and continue.

**Stop only for:**
1. **Any per-$1M golden number changes.** None may change (PLAN §C explains why). If one does, it's a bug.
2. The app won't start after two real attempts.
3. A pinned package version would have to change.

## Rules (paste into every junior brief)
> - `uv` only: `uv run ...`. Never bare `python`, `pip`, `pytest`, `node`, `npm`. Node tools: `uv run npm run build:css`, `uv run node --check <file>`.
> - Write only the files you own; propose other changes in your report.
> - Write files in chunks of at most ~150 lines per write. Never output a whole large file in one response.
> - Keep reports short: files written, the last 3 lines of each command's output, anything you're unsure about.
> - Tailwind class names must be whole literal strings in source. On SVG elements, use `setAttribute("class", …)`.
> - Rebuild CSS (`uv run npm run build:css`) after any class change.

## Testing budget: light (the Chief insists)
PLAN §C is the **whole** list: 5 new tests, a short list of allowed golden updates, and the usual command checks. No new frameworks, no UI automation, no coverage. Testers test; the Senior doesn't re-run what a tester already reported green. You have no browser, so **the Chief does the visual check**. Put PLAN §D's checklist in the report.

## Git: don't
Git is paused. This version doesn't touch the database (it's read-only).

## Final report (one message)
```
## v0.0.4b report: <one line>
**Status:** done / done with open items / stopped at Phase X (reason)
**What you'll see now:** ...
**How to run:** uv run npm run build:css  →  uv run app.py
**Gates:** A ✅ B ✅ C ✅ D ✅
**Golden numbers that moved (expected):** <test> old → new
**Please check in the browser:** <PLAN §D checklist>
**Open items:** ...
```
