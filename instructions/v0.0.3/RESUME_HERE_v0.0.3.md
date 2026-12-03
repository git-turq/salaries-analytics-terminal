# RESUME HERE: v0.0.3, continue from Phase B

**To:** the Senior Software Engineer. Read this **instead of** re-running anything that's already done.

## Where things stand (checked by the PM on 2026-11-26)
- **Phase A is done and its gate passed.** See `docs/BUILD_LOG.md` → `### Phase A`.
  - **Don't re-check it.** Trust the log: dependencies removed, logos and branding JSON copied, Tailwind build wired to `assets/tailwind.css`, `dist/` deleted.
- **Phase B has not started:** `flows.py` still merges "Other (k)", and `cache.py` and `branding.py` don't exist yet.
- **Start at `PHASE_B_backend.md`.** Then run C, D and E exactly as before, back to back, with no check-ins. Everything in `00_START_HERE_v0.0.3.md` still applies: the roles, the standing rules, no git, the stop conditions, the final report.

Before Phase B, read only:
- `SPEC_v0.0.3.md`;
- the phase file you're on;
- the mockup's script **when you reach Phase C**.

Don't re-read the whole skill folders. Look things up with their commands when you need them.

## New working rules (the last run kept hitting the output limit)

1. **Delegate everything that writes code to juniors.** That includes any step the phase files list under "Senior". You coordinate, integrate and write BUILD_LOG lines. Your own edits are small fixes only, a few lines each.
2. **Keep every response short.**
   - Never paste a whole file back.
   - Never echo a junior's full report. Summarize it in one or two lines.
   - Show only the **last 3 lines** of any command output (`uv run pytest -q` already prints a short summary).
   - In BUILD_LOG, one line per gate item: `✅ item: evidence`.
3. **Write big files in chunks.** No single write may exceed about **150 lines**. Create the file with its first part, then add the rest in further writes or appends. Put this sentence into every builder brief:
   > Write files in chunks of at most ~150 lines per write: create the file with the first part, then append the rest. Never output a whole large file in one response.

   This matters most for:
   - `assets/flowmap.js` (about 350 lines; write it in 3 chunks: helpers + layout, then drawing, then animation + hover + `dash_clientside` export);
   - `src/input.css`;
   - `salaries_terminal/layout.py`;
   - `salaries_terminal/guide.py`;
   - the notebook generator scripts.
4. **Don't verify work twice.** The tester checks; you read the tester's pass/fail lines and run only the gate. Don't re-run a check the tester just reported green.
5. **One junior per file still holds.** If a builder hits its limit mid-file, start a **fresh** junior on the **same** file with a brief to "continue `<file>` from where it stops; read it first; don't rewrite what's there". Don't start a second owner.
6. If you, the Senior, get cut off mid-phase: on restart, read the end of `docs/BUILD_LOG.md`, look at which files of the current phase exist, and continue from there. Don't redo finished steps.

## Log as you go
After each gate, append to `docs/BUILD_LOG.md`:
```
### Phase X
- ✅/❌ <gate item>: <evidence, one line>
Gate passed → continuing to Phase Y.
```
That log is how a future restart (or a new RESUME file) knows where to pick up.
