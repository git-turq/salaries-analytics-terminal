# START HERE: Salaries Analytics Terminal v0.0.3 (the redesign)

**To:** the Senior Software Engineer (you), running in Kilo Code.
**From:** the Technical Project Manager, for the Chief of Design and Implementation.
**Date:** 2026-11-26.

> **Restarting a run that already began?** Read `RESUME_HERE_v0.0.3.md` first. It says where to pick up and the output-limit rules.

v0.0.3 rebuilds the **look** of the app to the approved design (mockup R3). The numbers do not change; the screen does.

## This run is autonomous

The Chief will **not** be available between phases. Run **all five phases, A to E, back to back, on your own**. Don't wait for approval between phases. Each phase ends with a **gate**: a short self-check list. Pass the gate, write it in the BUILD_LOG, and go straight on to the next phase.

- **Gate fails:** fix it (yourself, or send it back to the junior who owns the file). Allow **two fix attempts per failing item**.
  - If it still fails and the app still runs, write it down as an open item and **keep going**.
  - If the app no longer starts, or the golden numbers are wrong, that is a blocker. See "Stop only for these".
- **The Chief reads one report at the very end** (template at the bottom). Write it for someone who has never used Dash.

### Stop only for these (write the report up to that point, then stop)
1. A golden number from SPEC §10 no longer matches, and you can't find a bug in your own change.
2. Something would require writing to `db/nba.duckdb`.
3. A pinned Python package version would have to change (`dash`, `pandas`, `duckdb`, `plotly`). Removing `dash-cytoscape` and `dash-mantine-components` is planned and allowed.
4. The map won't draw at all after two real attempts at Phase C's integration step.

Everything else (a color that looks slightly off, a spacing question, an awkward edge case) is **not** a reason to stop. Choose what matches the mockup most closely, note it as an open item, and continue. **Design questions are the Chief's**: list them in the report; don't invent new design.

## Who is who

| Role | Who | Does |
|---|---|---|
| Chief of Design and Implementation | the user | owns every design decision. Has never used Dash. MIS major, finance and statistics minors |
| Technical Project Manager | wrote these files | turned the approved mockup into the SPEC. Does not write code |
| **Senior Software Engineer** | **you** | run the phases: split the work, start the juniors, integrate, review, gate, report |
| Junior developers | sub-agents you start (DeepSeek v4 flash) | each builds or tests **one** fenced piece |

## Read these first, in this order

1. `instructions/v0.0.3/SPEC_v0.0.3.md`: **what** to build. The single source of truth for v0.0.3.
2. **The approved mockup:** `docs/design/mockups_R3/index.html`. Open it in a browser and click around: groups, "+k more", the magnifier, Guide, Names. **This is what the finished app must look and behave like.** Its `<script>` block is the reference implementation of the map; Phase C ports it.
3. `docs/design/DESIGN_DIRECTION.md`: the design rules, in plain words. Read the "Round 3 update" section closely.
4. Both skills:
   - `.kilo/skills/build-tailwind-css-reliably/SKILL.md`: this project already has **Tailwind v4.3.5** installed via npm.
   - `.kilo/skills/build-dash-apps-reliably/SKILL.md`, plus its `references/recipes.md`.
5. The phase file you're about to run.

The v0.0.1 SPEC (`instructions/SPEC_v0.0.1.md`) still defines **how the numbers are computed** (its sections 5–8). v0.0.3 changes none of that, apart from the one children change in SPEC_v0.0.3 §4.

## The phases

| Phase | File | Produces | Juniors |
|---|---|---|---|
| A | `PHASE_A_setup.md` | dependencies trimmed, design kit copied in, Tailwind build wired, baseline tests | you alone |
| B | `PHASE_B_backend.md` | full children lists, caching, branding data (team colors, logos, names) | 2 builders in parallel, then 1 tester |
| C | `PHASE_C_frontend.md` | the new page: Tailwind theme, the map script, top bar, panels, Guide | 3 builders in parallel, then you integrate, then 1 tester |
| D | `PHASE_D_notebooks.md` | notebooks updated to explain the new drawing | 1 writer |
| E | `PHASE_E_verify_and_handoff.md` | browser check against the mockup, fixes, README, final report | 2 testers in parallel, then fixes |

## How to run the juniors (every phase)

1. **You** read the phase file and do its "Senior: before the juniors" steps.
2. **Start the builders** named in the phase at the same time when it says parallel. Give each one **exactly** its "Junior brief" block, word for word, plus the standing rules below.
   - Each brief lists the files that junior **owns**. Two juniors never own the same file. Juniors may read anything but write only their own files.
3. **Integrate:** read their code, run the phase's checks, fix small things yourself. Send anything big back to the same junior with a precise note.
4. **Start the tester.** Testers never edit app code; they run checks and report pass or fail with the real command output.
5. **Gate:** run the phase's gate list yourself, write the result in `docs/BUILD_LOG.md` (one line per item: ✅ / ❌ + evidence), then **continue to the next phase**.

**Standing rules: paste these into every junior brief:**
> - Use `uv` only: `uv run ...`, `uv add ...`, `uv remove ...`. Never call `python`, `pip`, `pytest`, `node`, `npm` or `jupyter` directly. Node tools go through uv too: `uv run npm run build:css`, `uv run node --check <file>`.
> - Write only the files listed as yours. If another file needs a change, say so in your report.
> - Follow `instructions/v0.0.3/SPEC_v0.0.3.md` and the mockup `docs/design/mockups_R3/index.html`. If they disagree, the SPEC wins. If something is missing, ask the Senior; don't invent design.
> - Before using a Dash property not written in the SPEC, look it up: `uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py lookup <module.Component> <property>`.
> - Tailwind class names must appear **whole and literal** in source (`"bg-white"`, never `"bg-" + color`). Tailwind only finds classes it can read as text.
> - Finish with a short report: files written, commands run (with their last lines of output), anything you're unsure about.

## Git: don't

The Chief has **paused git** for this project. Do **not** run any git command: no add, commit, branch, stash or reset. The `.git` folder stays as it is. Record progress in `docs/BUILD_LOG.md` instead.

## Testing budget (pilot: keep it light)

SPEC §11 is the **whole** test plan. In short:
- the existing golden-number tests (kept);
- about 8 new small tests;
- `check-app`;
- a JavaScript syntax check;
- a Tailwind audit;
- one browser pass against a checklist.

**Don't** add test frameworks, UI automation suites, coverage, CI or snapshot tests. If Playwright isn't installed, don't install it; do the browser pass by hand or with whatever browser tool Kilo gives you. Spend minutes, not hours.

## Final report template (send once, at the end of Phase E, or when you stop)

```
## v0.0.3 report: <one-line summary>
**Status:** done / done with open items / stopped at Phase X (reason)
**What you'll see now (plain words):** ...
**How to run it:**
  uv sync
  uv run npm run build:css
  uv run app.py   → open http://127.0.0.1:8050
**Gates:** A ✅  B ✅  C ✅  D ✅  E ✅   (❌ items listed below)
**Checks run:** <command> → <result>   (one line each)
**Differences from the mockup:** (anything that looks or behaves differently, and why)
**Open items / design questions for the Chief:** ...
```
