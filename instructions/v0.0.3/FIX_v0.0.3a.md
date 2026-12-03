# FIX v0.0.3a: bands invisible, dropdowns collapsed

**To:** the Senior Software Engineer. A small fix on top of the finished v0.0.3 run. One junior builder plus you; no other phases.
**Found by:** the PM in a real browser on 2026-11-26. Phase E had skipped the visual pass ("no browser"), so neither bug was caught. Both fixes below were tested live in the browser and work.

Follow the standing rules and output-limit rules in `RESUME_HERE_v0.0.3.md`. No git.

## Bug 1: no bands or spokes on the map (`assets/flowmap.js`, line ~272)
**Cause:** `bandsSvg.className = "absolute left-0 top-0 overflow-visible";`. On an **SVG** element, `className` is a read-only `SVGAnimatedString`, so the assignment is silently ignored. The `<svg id="bands">` keeps its default `overflow: hidden` at 1×1 px, which clips all 21 paths. (The `div`/`button` `className` assignments on the other lines are fine.)

**Fix:** replace that line with:
```js
bandsSvg.setAttribute("class", "absolute left-0 top-0 overflow-visible");
bandsSvg.style.overflow = "visible";   // belt and braces: never depend on a class for this
```
Rule for the future: on SVG elements, always use `setAttribute("class", …)`.

## Bug 2: Team and Seasons dropdowns look empty (`layout.py`, `callbacks.py`)
**Cause:** Dash 4 puts `className` on the dropdown's inner `<button>`, which Dash's own CSS sets to `width: 100%` of an unstyled wrapper. Inside our flex row, that wrapper shrinks to about 49 px, so the selected value is hidden. `w-[230px]` on the Dropdown can't win, because Dash's rule is un-layered.

**Fix:**
- **layout.py:** wrap each `dcc.Dropdown` in its own sizing `html.Div`, and take the width off the Dropdown:
  ```python
  html.Div(dcc.Dropdown(id="team", ..., className=""), className="w-[230px] shrink-0 text-[13px]")
  html.Div(dcc.Dropdown(id="season-start", ..., className=""), className="w-[120px] shrink-0 text-[13px]")
  html.Div(dcc.Dropdown(id="season-end", ..., className=""), className="w-[120px] shrink-0 text-[13px]")
  ```
- **callbacks.py** (`update_view`): return `"season-error"` (error) and `""` (normal) for the two season `className` outputs, instead of `"w-[120px] season-error"` / `"w-[120px]"`.

## Junior F1 (builder)
> **Junior brief F1**
> You own: `assets/flowmap.js`, `salaries_terminal/layout.py`, `salaries_terminal/callbacks.py`.
> Apply exactly the two fixes in `instructions/v0.0.3/FIX_v0.0.3a.md`. Change nothing else.
> Then run, and report the last lines of each:
> - `uv run npm run build:css`
> - `uv run node --check assets/flowmap.js`
> - `uv run pytest -q`

If a test checks the old season class strings, update that assertion to the new strings. That's the only test edit allowed.

## Senior: check, then report
1. Make sure the new classes compiled: `Select-String -Path assets\tailwind.css -Pattern "shrink-0"` must find a match.
2. If you have any browser tool, open the app. Otherwise ask the Chief to refresh it and confirm all three:
   - the bands are visible, with their numbers;
   - the spokes fan out to the tiles;
   - Team shows the Celtics logo and name, and both season boxes show their years.
3. Append `### Fix v0.0.3a` to `docs/BUILD_LOG.md`, one line per check. Then send the Chief a three-line report.
