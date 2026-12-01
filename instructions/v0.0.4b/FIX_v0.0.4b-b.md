# FIX v0.0.4b-b: "kept · left" caption under the team box

**To:** the Senior Software Engineer. Small addition: one junior, three files, plus a short notebook touch. No git. Output-limit rules as before.

## What the Chief wants
A one-line **caption floating just under the team (hub) box**. It is **not a box**: no border, no fill, just text. It drifts with the hub, the same way the magnifier and group dots follow their boxes:

> **58.2% kept · 41.8% left**

(Those are the Celtics' real numbers for **minutes**, 2023-24 → 2025-26: 24,818 of 59,388 minutes left.)

**Meaning:** of everything the team produced in the selected seasons (in the selected stat), the share earned by players **still on the roster at the end of the window** (kept), and the share earned by players who **departed during the window** (left). The two add up to 100%.

## When it shows
- **Only** in Outflow = **for team**, and only with **per $1M off**.
- Hidden in "for next team" mode, in per $1M mode and in focus mode.

## Math
`left = (sum of view.outflow[*].production) ÷ view.team.production × 100`
- Use **all** outflow groups from the data, even ones hidden on screen.
- `kept = 100 − left`. Print both with 1 decimal.
- Skip the caption if team production ≤ 0.

## Changes
1. **`assets/flowmap.js`:**
   - **Create it:** in `render()`, when the conditions above hold, create `<div class="hubnote">` for the hub node and store it as `n.note`. Inner HTML:
     `<span class="v">58.2%</span> <span class="lbl">kept</span> · <span class="v">41.8%</span> <span class="lbl">left</span>`
     using the computed values.
   - **Clean up:** add `.hubnote` to the cleanup selector list that already removes `.node, .mag, .ghost, .gdot, .sidehint`.
   - **Make it follow the hub:** in the frame loop, next to where `n.mag`/`n.dot` are positioned, set `n.note.style.left = X + "px"` and `n.note.style.top = (Y + n.h / 2 + 14) + "px"`, where X and Y are the hub's floated center. Centering comes from the CSS.
2. **`src/input.css`**, inside `@layer components`:
   ```css
   .hubnote { @apply pointer-events-none absolute -translate-x-1/2 whitespace-nowrap font-mono text-[13px] text-ink-2; }
   .hubnote .v { @apply font-medium text-ink; }
   .hubnote .lbl { @apply font-sans text-[12px] text-ink-3; }
   ```
   Then run `uv run npm run build:css`.
3. **`salaries_terminal/guide.py`:** add a section, `html.H3("Kept · left")`:
   > Under the team box, in "for team" mode: of everything the team produced in the selected seasons, the share earned by players still on the roster at the end of those seasons (**kept**), and by players who departed along the way (**left**). In portfolio terms: of all the returns earned this period, how much came from holdings you still own, and how much from positions you sold. It's weighted by output (a departed star moves it a lot; a departed bench player barely does). With **minutes** selected, it shows how much of the rotation is still here. Neither number is good or bad on its own; it describes turnover.

## Junior I1 (builder)
> **Junior brief I1**
> You own: `assets/flowmap.js`, `src/input.css`, `salaries_terminal/guide.py`. Apply `instructions/v0.0.4b/FIX_v0.0.4b-b.md` exactly; change nothing else. Use only the new class names `hubnote`, `v` and `lbl`, as whole literal strings.
> Report the last lines of `uv run npm run build:css`, `uv run node --check assets/flowmap.js` and `uv run pytest -q`.

## Notebook (Senior or the same junior, small)
In `dev/make_notebook_03.py`, add a final short section, **"Kept vs left: what share of the output is still here"**:
- one markdown cell with the definition and the portfolio analogy above;
- one code cell computing kept/left for BOS (2023-24 → 2025-26, for team) for **production** and for **minutes**, live from `cached_flow_view`;
- one markdown sentence on why minutes reads as rotation continuity.

Re-execute notebook 03 with no errors.

## Check
Append `### Fix v0.0.4b-b` to BUILD_LOG (one line per item). Then ask the Chief to refresh and confirm:
- **Minutes, Celtics:** "58.2% kept · 41.8% left" floats under the team box and drifts with it.
- It disappears in **for next team** mode, with **per $1M** on, and in focus mode.
- The Guide has the "Kept · left" section.
