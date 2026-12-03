# START HERE: Salaries Analytics Terminal v0.0.1 (pilot)

**To:** the Senior Software Engineer (you), running in Kilo Code.
**From:** the Technical Project Manager, for the Chief of Design and Implementation.
**Date:** 2026-11-21.

## Who is who

| Role | Who | Does |
|---|---|---|
| Chief of Design and Implementation | the user | owns every design decision. Has never used Dash. MIS major with finance and statistics minors |
| Technical Project Manager | wrote these files | turned the Chief's design into the SPEC. Does not write code |
| **Senior Software Engineer** | **you** | run each phase: split work, start the junior agents, integrate, review, commit, report |
| Junior developers | sub-agents you start (DeepSeek v4 flash) | each builds or tests **one** clearly fenced piece |

## Read these first, in this order (all of them, before Phase 0)

1. `instructions/SPEC_v0.0.1.md`: **what** to build. The single source of truth.
2. `docs/reference/handwritten_notes_transcription.md`: the Chief's own sketch and formulas, typed out. Look at the PDF next to it too if you can read images. It shows the intended *feel* of the screen.
3. `.kilo/skills/build-dash-apps-reliably/SKILL.md`, plus its `references/contracts.md` and `references/recipes.md`: how to build and check Dash apps here.
4. `docs/reference/NBA_schema_current_2026-10-17.md`, **sections 1–2, 10, 11 only**: what the tables mean. It is long; the rest is data-collection history.
5. The phase file you are about to run.

## The phases

The Chief may hand you **one phase at a time**. Each phase file stands alone: it says what must already exist, what to build, who builds it, and how you know it's done.

| Phase | File | What it produces | Parallel tracks |
|---|---|---|---|
| 0 | `PHASE_0_setup.md` | dependencies, folders, BUILD_LOG, data sanity check | you alone |
| 1 | `PHASE_1_backend_shell_float.md` | the numbers (`flows.py`), the empty page, the float script | 3 builders in parallel, then 1 tester |
| 2 | `PHASE_2_map_and_controls.md` | the live map: controls drive the numbers, the base map draws | 2 builders in parallel, then 1 tester |
| 3 | `PHASE_3_interactions.md` | expand/collapse, Direct/Agents, focus mode, float wired in | 1 builder, then 1 tester |
| 4 | `PHASE_4_notebooks.md` | 4 explanatory notebooks for the Chief | 4 writers in parallel, then your review |
| 5 | `PHASE_5_verify_and_handoff.md` | light final checks, README, hand-off | 2 testers in parallel, then fixes |

## How to run the junior agents (Kilo Code)

Kilo manages its own agents. **Use this pattern for every phase:**

1. **You (Senior) read the phase file fully and do its "Senior: before the juniors" steps.**
2. **Start the builder juniors for that phase at the same time** when the phase says they are parallel. Use Kilo's sub-task or sub-agent feature (Orchestrator-style delegation is fine).
   - Give each junior **exactly** the "Junior brief" block from the phase file, copied word for word, plus the two standing rules below.
   - Each brief names the **files that junior owns**. Two juniors never own the same file. A junior may *read* anything but may *write* only its own files.
3. **When the builders report done, you integrate:** read their code, run the phase's checks, and fix small things yourself. For anything big, send it back to the same junior with a precise note.
4. **Then start the tester junior(s)** with their brief. Testers **never edit app code**. They run checks and report pass/fail with the exact command output. A failing check goes back to you.
5. **Close the phase:** update `docs/BUILD_LOG.md`, then commit (rule below), then report to the Chief using the template at the bottom of this file.

**Standing rules: paste these into every junior brief:**
> - Use `uv` only: `uv run ...`, `uv add ...`. Never call `python`, `pip`, `pytest` or `jupyter` directly.
> - Write only the files listed as yours. If you think another file needs a change, say so in your report instead of changing it.
> - Follow `instructions/SPEC_v0.0.1.md`. If something is unclear or missing, stop and ask; do not invent a rule.
> - Before using a Dash/DMC/Cytoscape property not written in the SPEC, look it up:
>   `uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py lookup <module.Component> <property>`
> - Finish with a short report: files written, commands run (with their last lines of output), anything you are unsure about.

## Git

- Commit **at the end of each phase**: `git add -A` then `git commit -m "v0.0.1 phase N: <summary>"`.
- **If git refuses to commit** (for example "Please tell me who you are" / no user.name or user.email configured), **do not configure git, do not invent a name or email, do not force anything.** Skip the commit, write "commit skipped: <git's message>" in BUILD_LOG and in your report, and carry on. The Chief will set up git themselves.
- Never push. There is no remote.
- Do not add `db/nba.duckdb` to `.gitignore` and do not remove it from the folder. Do add `.ipynb_checkpoints/` and `.pytest_cache/` to `.gitignore` in Phase 0.

## Testing budget

This is a pilot. The SPEC's section 14 is the **whole** test plan:
- ~15 golden-number assertions;
- ~5 structure tests;
- the skill's `check-app`;
- one browser click-through.

Don't add more test files, fixtures, coverage, CI or UI-automation frameworks. Spend minutes, not hours.

## When to stop and ask the Chief

- A golden number doesn't match and the code follows the SPEC.
- A pinned package version seems to need changing.
- Anything would require writing to `db/nba.duckdb`.
- The float can't find the Cytoscape instance (SPEC §13) after a real attempt. Ship without the float, and ask.
- Any design question: colors, wording, layout, behavior. **The Chief decides design.** Propose, don't decide.

## Phase report template (send this to the Chief at the end of every phase)

```
## Phase N report: <one-line summary>
**Status:** done / done with open items / blocked
**What now works (in plain words):** ...
**How to see it:** uv run app.py → open http://127.0.0.1:8050 → ...
**Checks run:** <command> → <result>  (one line each)
**Commit:** <hash> or "skipped: <reason>"
**Open items / questions for the Chief:** ...
```

Write the "what now works" part for someone who has never used Dash. Say what they will see and click, not which callback changed.
