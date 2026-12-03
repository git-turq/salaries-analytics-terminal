# FIX v0.0.3c: segment text, focus exit, new name and logo

**To:** the Senior Software Engineer. Four small changes; one junior builder plus you. No git. The output-limit rules from `RESUME_HERE_v0.0.3.md` apply.

**Not part of this fix:** the other-league data fix (`data_fix/other_league/`). Its answers aren't back yet. Don't touch the database or `flows.py`.

The PM tested every change below live in a browser on 2026-12-01. They work as written.

## 1. Selected segment turns solid green with invisible text (`src/input.css`)
**What the Chief sees:** clicking "For next team" (or any segment) leaves it a solid green block with no readable text. It only reads correctly after clicking somewhere else on the page.

**Cause:** Dash's own CSS gives a focused option green text:
```css
.dash-options-list-option:not(:has(input[disabled])):focus-within { color: var(--Dash-Fill-Interactive-Strong); }
```
That's the same green as our selected background. Its selector is more specific than our `.seg .dash-options-list-option.selected`, so it wins while the option has focus.

**Fix:** in the un-layered "Dash 4 overrides" block, replace the `.seg .dash-options-list-option.selected { … }` rule with:
```css
.seg .dash-options-list-option.selected,
.seg .dash-options-list-option.selected:hover,
.seg .dash-options-list-option.selected:focus-within { background: var(--t-strong); color: #fff; font-weight: 500; }
```
Rebuild the CSS afterwards.

## 2. Clicking the focused group should leave focus mode (`assets/flowmap.js`, about line 120)
**The Chief's request:** in focus mode, **"Back to full map"** and **clicking the focused group itself** both return to the full map. Back already works. Clicking the group does nothing, because its click handler starts with `if (state.focus) return;`.

**Fix:** change the group's click handler so that, when in focus mode, it does exactly what Back does:
```js
el.onclick = function() {
  if (state.focus) { state.focus = null; build(); return; }   // same as Back (FIX_v0.0.3c)
  state.open[n.side] = state.open[n.side] === n.g.key ? null : n.g.key;
  if (!state.open[n.side]) state.focus = null;
  build();
};
```
After leaving focus, the group stays open, the same as with Back. Clicking it again closes it, as usual.

## 3. New name: "NBA Salary-Production Tool"
- `salaries_terminal/config.py`: `APP_TITLE = "NBA Salary-Production Tool"` (the browser tab title).
- `salaries_terminal/layout.py`: the top-bar title text becomes "NBA Salary-Production Tool".
- Update the old name "Salaries Analytics Terminal" in the module docstrings, the first comment line of `flowmap.js`, and README's title and first sentence. Leave the `instructions/` files and the BUILD_LOG history alone.

## 4. SPT logo in the top bar and on the browser tab
The PM has already prepared these files, so **don't** regenerate them:

| File | What it is |
|---|---|
| `assets/sptlogo/SPTLogo.jpeg` | the Chief's original (1024 px, white background). Don't use it directly |
| `assets/sptlogo/spt_mark.png` | trimmed, transparent black mark, 221×128 px, for the top bar |
| `assets/favicon.ico` | the browser-tab icon (16/32/48/64 px, white background) |
| `assets/sptlogo/spt_favicon_64.png` | the same icon as PNG (spare) |

- **Browser tab:** nothing to code. Dash automatically serves `assets/favicon.ico` as the page icon. Browsers cache favicons, so if the old Plotly icon still shows, hard-refresh (Ctrl+F5) or open the page in a new tab.
- **Top bar:** replace the title `html.Div` with:
  ```python
  html.Div(
      [html.Img(src="/assets/sptlogo/spt_mark.png", alt="SPT logo", className="h-[22px] w-auto"),
       html.Div("NBA Salary-Production Tool", className="text-[14px] font-semibold tracking-[-0.01em]")],
      className="mr-1 flex shrink-0 items-center gap-2",
  )
  ```

## 5. Keep the top bar on one row at 1440 px (`layout.py`)
The longer name plus the logo pushes the bar about 70 px too wide at a 1440 px window, and the Guide and under-panel buttons fall off the right edge. The PM tested this exact set at 1440 px, and it fits:
- `html.Header` classes: change `gap-4` to `gap-3` and `px-4` to `px-3`, and add `overflow-x-auto`. On smaller screens the bar then scrolls instead of hiding buttons.
- Team dropdown wrapper: `w-[230px]` → `w-[190px]`.
- Both season dropdown wrappers: `w-[120px]` → `w-[108px]`.
- The title block gets `shrink-0` (it's already in the snippet above), so the name can't be squeezed under the Team label.

## Junior G1 (builder)
> **Junior brief G1**
> You own: `src/input.css`, `assets/flowmap.js`, `salaries_terminal/config.py`, `salaries_terminal/layout.py`, `README.md`.
> Apply sections 1–5 of `instructions/v0.0.3/FIX_v0.0.3c.md` exactly. Change nothing else. Don't edit or regenerate the files in `assets/sptlogo/` or `assets/favicon.ico`.
> Then run, and report the last lines of each:
> - `uv run npm run build:css`
> - `uv run node --check assets/flowmap.js`
> - `uv run pytest -q`
> If `tests/test_layout.py` checks the old title text, update that assertion to the new name. That's the only test edit allowed.

## Senior: check, then report
1. `Select-String -Path assets\tailwind.css -Pattern "focus-within"` finds the new rule, and `Select-String -Path assets\tailwind.css -Pattern "h-\\[22px\\]"` finds the logo size.
2. Append `### Fix v0.0.3c` to `docs/BUILD_LOG.md`, one line per section.
3. Ask the Chief to refresh (Ctrl+F5) and confirm all five:
   - (a) "For next team" shows white text right after clicking;
   - (b) in focus mode, clicking the group returns to the full map;
   - (c) the new name sits next to the SPT logo;
   - (d) the tab shows the SPT icon;
   - (e) the whole top bar is visible, with nothing cut off on the right.
