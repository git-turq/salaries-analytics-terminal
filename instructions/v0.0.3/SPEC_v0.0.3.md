# SPEC v0.0.3: Salaries Analytics Terminal, redesign

Single source of truth for v0.0.3. The **visual and behavioral reference** is the approved mockup, `docs/design/mockups_R3/index.html`. Open it in a browser before writing any code. When this SPEC and the mockup disagree, this SPEC wins.

## 1. Goal

Make the running app look and behave like mockup R3. Concretely:

- a light page with one top bar;
- a hub-and-spoke map of tinted team tiles with logos;
- thick bands with the number inside;
- "+k more" that expands;
- a magnifier focus mode;
- a Guide side panel;
- Tailwind CSS throughout.

**Not in v0.0.3:**
- new metrics;
- per-$1M on the map (it's still computed in the data, just not shown);
- headline number cards;
- dark mode;
- phone layouts;
- other leagues.

## 2. What changes, file by file

| File | v0.0.3 |
|---|---|
| `salaries_terminal/flows.py` | **Edit.** `build_children` returns **every** child, sorted; no server-side "Other (k)" merge. `params` gains `top_n`. See §4 |
| `salaries_terminal/cache.py` | **New.** Cached wrapper around `compute_flow_view`. See §4.3 |
| `salaries_terminal/branding.py` | **New.** Team colors, city/nickname split, logo URLs, conference logos. See §5 |
| `salaries_terminal/branding/team_colors.json`, `conference_colors.json` | **New** (copied in Phase A from the design kit) |
| `salaries_terminal/guide.py` | **New.** Builds the Guide panel's content. See §7.1 |
| `salaries_terminal/layout.py` | **Rewrite.** Plain Dash components and Tailwind classes. No DMC, no Cytoscape. See §6 |
| `salaries_terminal/callbacks.py` | **Rewrite.** See §7 |
| `salaries_terminal/config.py` | **Edit.** Remove `COLORS`, `MODE_PER`, `MODE_PCT`. Add `GOOGLE_FONTS_URL` (§9.4). Keep everything else |
| `app.py` | **Edit.** Add `external_stylesheets=[GOOGLE_FONTS_URL]`. Keep the `_set_react_version` line as it is |
| `assets/flowmap.js` | **New.** The map, ported from the mockup's script. See §8 |
| `assets/tailwind.css` | **New, generated** by the Tailwind build. Never hand-edited |
| `assets/logos/*.png`, `assets/logos/conf/*.png`, `assets/icons/*.svg` | **New** (copied or written in Phases A and C) |
| `src/input.css` | **Rewrite.** Tailwind v4 theme and component classes. See §9 |
| `package.json` | **Edit.** The build writes to `assets/tailwind.css`. See §9.1 |
| `salaries_terminal/elements.py`, `salaries_terminal/styles.py`, `assets/float.js`, `assets/hover.js`, `assets/style.css`, `tests/test_elements.py`, `dist/` | **Delete** (replaced) |
| `pyproject.toml` | `uv remove dash-cytoscape dash-mantine-components` |
| `notebooks/03_…`, `notebooks/04_…` | **Edit** (Phase D) |
| `README.md` | **Edit** (Phase E) |

`data.py` and `metrics.py` don't change. The rest of `flows.py` doesn't change.

## 3. How the page works now (architecture)

```
 controls (Dash)  ──►  update_view (Python)  ──►  dcc.Store "flow-view"  ──┐
 team, seasons,         cached compute_flow_view    (all numbers, JSON)    │
 outflow, sep. FA                                                           ▼
                                               clientside callback ──► window.dash_clientside.sat.render_map
 names toggle  ─────────────────────────────────────────────────────►   (assets/flowmap.js draws the map
 dcc.Store "branding" (static, colors/logos) ────────────────────────►    inside the #flow-map div)
```

- **Python computes every number** and hands them over as the FlowView dict (unchanged shape apart from §4).
- **The browser draws the map.** `assets/flowmap.js` builds plain DOM boxes and one SVG layer inside `#flow-map`, and animates them (float, hover grow). Clicks on groups, "+k more", the magnifier and Back are handled **in the browser**, with no server round trip.
  - **Why:** the float and the bands that follow the boxes must update every animation frame, which Dash callbacks can't do. It also makes clicks instant.
- Changing a control computes a new FlowView. The map then **resets its open/expanded/focus state** to the defaults (§8.3). Changing **Names** only redraws the labels and keeps the state.

## 4. Backend changes

### 4.1 `build_children` keeps every child
Delete the `if len(children) > TOP_N_CHILDREN:` merge block in `flows.build_children`.

- Children stay sorted as today: `(rows == 0, -production)`. The largest come first, and children with no salaried rows come last.
- Everything else in each child dict stays the same, including `direct`/`agents` when FA is off.
- `TOP_N_CHILDREN` stays in `config.py`. It now only travels to the browser (§4.2).

### 4.2 `params.top_n`
`compute_flow_view` adds `"top_n": TOP_N_CHILDREN` to `view["params"]`. Nothing else changes in the FlowView shape.

### 4.3 Caching (`salaries_terminal/cache.py`)
```python
import functools
from salaries_terminal.data import load_tables
from salaries_terminal.flows import compute_flow_view

@functools.lru_cache(maxsize=256)
def cached_flow_view(team_id: str, start: str, end: str, separate_fa: bool, outflow_basis: str) -> dict:
    return compute_flow_view(load_tables(), team_id, start, end, bool(separate_fa), outflow_basis)
```
- Callers must **not** mutate the returned dict. Dash only serializes it, so that's fine.
- **Why:** one view takes about 1.5–2 s to compute. Toggling back and forth should be instant the second time.
- `app.py` warms the default view once at startup: `cached_flow_view("BOS", "2023-24", "2025-26", True, "For team")`.

## 5. Branding (`salaries_terminal/branding.py`)

Source files, copied in Phase A from the design kit `docs/design/mockups_R3/`:
- `salaries_terminal/branding/team_colors.json`: `{TEAM_ID: {"strong": "#hex", "tint": "#hex", "city": str, "nick": str}}` for all 30 teams. `strong` is a text-safe color on white; `tint` is the hue used for soft fills.
- `salaries_terminal/branding/conference_colors.json`: `{conference name: {"file": "acc.png", "color": "#hex"}}`. 32 conferences; names match `college.college_conf` exactly ("ACC", "Big Ten", "A-10", "Sun Belt", …).

`branding.py` exposes **one function**, `get_branding() -> dict` (cached with `functools.lru_cache`), returning:

```python
{
  "teams": {
    "BOS": {"full": "Boston Celtics", "city": "Boston", "nick": "Celtics",
            "strong": "#0A6B28", "tint": "#148336", "logo": "/assets/logos/BOS.png"},
    ...  # all 30, keyed by team_id; "full" comes from the database's team_fullname
  },
  "by_full": {"Boston Celtics": "BOS", ...},     # child labels are full names → look up the team
  "conferences": {
    "ACC": {"color": "#194081", "logo": "/assets/logos/conf/acc.png"},
    ...
  },
}
```
Rule: `city + " " + nick == full` for every team. Example: Portland is city "Portland", nick "Trail Blazers".

## 6. Page layout (`salaries_terminal/layout.py`)

Whole page: `html.Div(className="grid h-screen grid-rows-[auto_1fr] bg-canvas font-sans text-ink antialiased")` with two rows: the top bar, then the map area. **No `dmc.*`, no `cyto.*` anywhere.**

### 6.1 Top bar (one row, `whitespace-nowrap`)
`html.Header(className="flex items-center gap-4 whitespace-nowrap border-b border-line bg-bar px-4 py-2.5")`, left to right:

| Item | Component and id | Details |
|---|---|---|
| App name | SPT logo `spt_mark.png` (22 px tall) + `"NBA Salary-Production Tool"` | `text-[14px] font-semibold`. Regular case. **No colored square**. Renamed and logo added in FIX_v0.0.3c; the tab icon is `assets/favicon.ico` |
| Team | label `Team` + `dcc.Dropdown(id="team")` | all 30 teams sorted by full name. Each option's label is a component: `html.Span([html.Img(src=logo, className="h-5 w-5 object-contain"), html.Span(full)], className="flex items-center gap-2")`, plus `"search": full`. `value="BOS"`, `clearable=False`, `searchable=True`. **Wrap it** in `html.Div(className="w-[230px] shrink-0 text-[13px]")`. Dash 4 puts `className` on an inner button set to 100% of a shrinking wrapper, so the width must be on our own wrapper (FIX_v0.0.3a) |
| Seasons | label `Seasons` + `dcc.Dropdown(id="season-start")`, a "–", `dcc.Dropdown(id="season-end")` | all 22 seasons. Defaults 2023-24 and 2025-26. `clearable=False`. Each one wrapped in `html.Div(className="w-[120px] shrink-0 text-[13px]")` |
| Outflow | label `Outflow` + `dcc.RadioItems(id="outflow-basis")` | options "For team" / "For next team"; value "For team"; `className="seg"`, `inline=True`. Styled as a segmented control by §9.2's Dash override CSS |
| Separate FA | label `Separate FA` + `dcc.Checklist(id="separate-fa")` | one option `{"label": "Separate FA", "value": "on"}` (the text is visually hidden by CSS but kept for screen readers); value `["on"]`; `className="switch-wrap"`. Styled as a switch by §9.2 |
| Names | label `Names` + `dcc.RadioItems(id="names")` | options `{"label": "Full", "value": "full"}`, `{"label": "Nickname", "value": "nick"}`; value "full"; `className="seg"`, `inline=True` |
| (right side, `ml-auto`) Guide | `html.Button(id="btn-guide", className="tool")` | icon `html.Img(src="/assets/icons/guide.svg", className="h-4 w-4")` + text "Guide" |
| Under panel | `html.Button(id="btn-under", className="tool px-2", title="Under panel")` | icon only: `/assets/icons/panel-under.svg` |

- Control labels are `html.Span(..., className="ctl-label")`: small, **sentence case**, grey.
- There's no Metric control and no Mode control in v0.0.3. Game Score is the only metric, and the map always shows points and % together.

### 6.2 Map area
```python
html.Main(id="map-area", className="relative overflow-hidden", children=[
    html.H1("production flow", className="pointer-events-none absolute left-6 top-4 z-10 text-[26px] font-semibold tracking-[-0.015em] text-ink"),
    html.Div(id="flow-map", className="absolute inset-0"),          # flowmap.js draws in here; Dash never sets its children
    html.Aside(id="side-panel", className="panel guide right-0 top-0 bottom-0 w-[380px] translate-x-full overflow-y-auto border-l border-line px-6 py-5",
               children=[ <header row: "Guide" + close button id="close-guide">, html.Div(id="guide-body") ]),
    html.Aside(id="under-panel", className="panel bottom-0 left-0 right-0 h-[210px] translate-y-full border-t border-line px-6 py-4",
               children=[ <header row: "Under panel" + close button id="close-under">, html.P("Empty for now.", className="mt-2 text-[13px] text-ink-3") ]),
])
```
The title is **lowercase, IBM Plex Sans semibold**: plain on purpose. Not a serif, not a display font.

Stores and helpers, outside `#map-area`:
- `dcc.Store(id="flow-view")`
- `dcc.Store(id="branding", data=get_branding())`
- `html.Div(id="flow-map-status", hidden=True)`, the clientside callback's dummy output

**Panels never push or resize the map.** They're absolutely positioned overlays that slide in. Toggling them only swaps `translate-x-full` / `translate-y-full`. This is how v0.0.3 fixes the "under panel breaks the page" bug.

## 7. Callbacks (`salaries_terminal/callbacks.py`)

| # | Callback | Inputs → outputs | Rule |
|---|---|---|---|
| 1 | `update_view` (Python) | team, season-start, season-end, separate-fa, outflow-basis → `flow-view.data`, `season-start.className`, `season-end.className` | If start > end: **don't update** the view (`no_update`), and give both season dropdowns the class `season-error`. Otherwise return `cached_flow_view(team, start, end, "on" in sep_fa, basis)` and the class `""`. (Width lives on the wrapper `Div`, per FIX_v0.0.3a) |
| 2 | `render_map` (**clientside**) | `flow-view.data`, `names.value`, State `branding.data` → `flow-map-status.children` | `ClientsideFunction(namespace="sat", function_name="render_map")`. Returns `""` |
| 3 | `toggle_panels` (Python) | n_clicks of `btn-guide`, `close-guide`, `btn-under`, `close-under`, State both panels' `className` → both panels' `className`, both buttons' `className` | Toggles `translate-x-full` (side) or `translate-y-full` (under) in the panel's class string, and `on` in the button's class string (`tool` ↔ `tool on`; the under button is `tool px-2` ↔ `tool px-2 on`). Keep the rest of each class string exactly as written in §6 |
| 4 | `update_guide` (Python) | `flow-view.data`, `names.value` → `guide-body.children` | `guide.build_guide(view, get_branding(), names)`, see below |

Write `"on" in value` for the switch; never `value == ["on"]`.

### 7.1 Guide content (`guide.build_guide(view, branding, names) -> list`)
Copy the mockup's Guide wording: open the mockup, click **Guide**, and match its sections and sentences. Build it from `html.H3`, `html.P` and `html.Div(className="calc")` children, all inside the `.guide` panel so they pick up its styles.

| Section | Content |
|---|---|
| Reading the map | uses the selected team's nickname, e.g. "The Celtics sit in the middle…". Mentions the magnifier zooming into one group |
| Production points | the Game Score formula as a `calc` block. Then the **fixed** worked example, Jayson Tatum, Celtics, 2023-24 (per-game averages): `26.9 + 3.64 − 13.51 − 0.44 + 0.63 + 2.16 + 1.00 + 3.43 + 0.42 − 0.80 − 2.50 = 20.93 Game Score × 74 games = 1,548.8 production pts`. These are real database values; don't recompute or change them |
| % of team | live example: the largest **inflow** group of the current view, e.g. `Draft: 10,419 ÷ 24,340 = 42.8%` ("Else" shown as "Other") |
| Outflow: for team vs. for next team | the mockup's paragraph, including that players who left in the last selected season show nothing yet in "for next team" mode, and that its percentages don't add to 100% |
| Separate FA | on: its own group; off: folds into NBA or Other |
| "+ more" | the six largest are shown; click to list them all |
| What's left out | regular season only; player-seasons with no recorded salary are left out, with the live count `view["team"]["excluded_no_salary"]` |

This panel is the **only** place explanations and data notes appear. The map shows no subtitles or notes.

## 8. The map script (`assets/flowmap.js`)

### 8.1 Contract
```js
window.dash_clientside = Object.assign({}, window.dash_clientside, {
  sat: { render_map: function (view, names, branding) { /* draw into #flow-map */ return ""; } }
});
```
- Ignore calls where `view` or `branding` is null; return `""`.
- Port the mockup's script (`docs/design/mockups_R3/index.html`, the second `<script>` block). Keep its **algorithms, constants and look**: the `identify`, `kidsFor`, `build`, `render`, `fit` and `frame` functions, and the hover-grow handler.
- Replace the mockup's globals as follows:

| Mockup | App |
|---|---|
| `window.MOCK.views[...]` | the `view` argument |
| `window.MOCK.teams`, `byFull`, `window.CONF` | `branding.teams`, `branding.by_full`, `branding.conferences` |
| `logos/BOS.png`, `logos/conf/x.png` | the `logo` URLs from branding |
| `TOP_N = 6` | `view.params.top_n` |
| `#mapwrap` (size for `fit`) | `#flow-map` |
| `#backBtn` in the HTML | a `<button class="tool">` that flowmap.js creates **inside `#flow-map`**, absolutely positioned at `left: 24px; top: 62px` (under the title), hidden unless in focus mode |
| `guide()` | **remove** (Python builds the Guide, §7 #4) |
| control wiring (`teamSel`, `sync`, `update`, URL params) | **remove** (Dash owns the controls) |
| `applyTeam()` | keep the part that sets `--t-strong` and `--t-tint` on `document.documentElement` from `branding.teams[view.team.team_id]`. The top bar's selected states use those variables too |

- On SVG elements, set classes with `setAttribute("class", …)`. Their `className` is read-only and silently ignores assignment. Give the bands `<svg>` an inline `style.overflow = "visible"` as well (FIX_v0.0.3a).
- Add these listeners **once**, guarded by a flag on `window`: the `requestAnimationFrame` loop, the `mousemove`/`mouseleave` hover handler (on `#flow-map`), and the window `resize` → `fit()`.

### 8.2 What the map shows (same as the mockup)
- **Hub** (center): team logo (64 px), city (small) over nickname (big, uppercase, team color), then the total production points in mono with a small "production pts" unit. It's filled with the team tint at about 13% and has a 1.5 px team-color border.
  - **No other text:** no player counts, no "rows left out". That moved to the Guide.
- **Groups:**
  - left (came from): Draft, NBA, Free Agency, Other;
  - right (went to): Free Agency, NBA, Other.
  - "Else" is **displayed as "Other"**. The data key stays `in:Else`/`out:Else`. With Separate FA off, Free Agency isn't a group (the data already handles this).
  - Each group is a compact pastel box: UPPERCASE name, then `"8,670 pts"` and `"35.6%"` side by side. Production of 0 or null shows "—" and no %.
- **Hub ↔ group bands:**
  - thick, no arrowheads; width = 18 + 30 × (production ÷ largest group production);
  - colored with the group's band pastel;
  - stacked in their own slots on the hub edge;
  - the number plus " →" sits on a flat 66 px lead at the hub end, in DM Mono;
  - zero or null production draws a dashed grey hairline with no number.
- **Open group:** a dot on its outer edge; thin spokes (width 1.5–7.5 by production) fan out to its tiles.
- **Tiles:** one column beside the group, or two columns when there are more than 8, with the largest sources in the inner column. Second-column spokes are drawn at 45% opacity.
  - **NBA team:** logo, city (small, tinted) over nickname, then pts + %, with the % in that team's own color. Tinted with its own team color (about 11% fill, 32% border).
  - **College conference:** conference logo and name, tinted with the conference color.
  - **Plain source** (Retired, No US college, High school, No previous team, Comeback, Undrafted free agent, Waived unclaimed…): neutral grey.
  - **"+k more":** white with a dashed border; its numbers are the sums of the hidden children.
    - **Compute its % as (sum of production ÷ `view.team.production`) × 100.** Don't add up the children's rounded %s.
    - Clicking it shows every child, followed by a "Show fewer" tile that collapses them again.
  - Merge only when a group has **more than `top_n + 1`** children. A group with exactly 7 shows all 7.
- **Names toggle:** "Full" shows city over nickname, on tiles and the hub. "Nickname" shows only the nickname.
- **"came from" / "went to":** small grey labels above each side's group column.

### 8.3 Interactions
| Action | Result |
|---|---|
| New FlowView arrives (any control except Names), including first load | reset state: **every group closed** (the overview: hub plus groups, no tiles); nothing "more"-expanded; no focus (FIX_v0.0.3b) |
| Names changes | redraw with the same state |
| Click a group that has children | open it (closing the other open group on that side), or close it if it's already open |
| Click "+k more" / "Show fewer" | expand / collapse that group's full list |
| Magnifier (small round button above an open group's dot) | **focus mode:** only the hub plus that one group and **all** its children remain; the other side and other groups disappear. The view zooms to fit them (scale cap 1.6) and centers. The Back button shows |
| Back button | leave focus mode (the group stays open) |
| Cursor within 18 px of anything clickable (group, "+k more", "Show fewer", magnifier, Back) | it grows to 1.06 with eased easing and gets a 2 px ring in its own color; it stops floating while near |
| Always | gentle float: ±4 px (hub ±2 px), 5–8 s sine periods, bands follow every frame. Disabled under `prefers-reduced-motion` |

Clicking the hub or a team tile does nothing in v0.0.3.

## 9. Styling (Tailwind v4)

### 9.1 Build
- `package.json` script: `"build:css": "tailwindcss -i ./src/input.css -o ./assets/tailwind.css --minify"`.
- Run it with **`uv run npm run build:css`**. Node comes from the `nodejs-wheel-binaries` dev dependency.
- Dash auto-loads every `.css` and `.js` in `assets/`, so nothing else is needed to include it.
- **Rebuild the CSS after any change to classes in `.py` or `.js` files.** A class that wasn't in the source at build time doesn't exist in the browser.

### 9.2 `src/input.css` (v4 syntax)
```css
@import "tailwindcss";
@source "../salaries_terminal";
@source "../assets/flowmap.js";

@theme {
  --font-sans: "IBM Plex Sans", system-ui, sans-serif;
  --font-mono: "DM Mono", ui-monospace, monospace;
  --color-ink: #1C1C1C;   --color-ink-2: #4B515A;   --color-ink-3: #7D838C;
  --color-line: #E4E6EB;  --color-line-2: #D3D7DE;
  --color-canvas: #FFFFFF; --color-bar: #FAFAFF;
  --color-neg: #B9463F;   --color-neg-band: #F0CFCB;
}

:root {
  --t-strong: #0A6B28; --t-tint: #148336;               /* set per team by flowmap.js */
  --g-draft: #E4ECF8;  --g-draft-b: #C3D4EE;            /* group pastels: fill / band */
  --g-nba: #FCE8D8;    --g-nba-b: #F2C7A5;
  --g-fa: #F8E1E1;     --g-fa-b: #EBBDBD;
  --g-other: #EFF1F4;  --g-other-b: #D5DAE1;
  /* Dash 4 dcc components read these variables: match them to the design */
  --Dash-Fill-Interactive-Strong: var(--t-strong);
  --Dash-Text-Strong: #1C1C1C;
  --Dash-Stroke-Strong: #D3D7DE;
}

@layer components {
  /* port every class from the mockup's <style type="text/tailwindcss"> block:
     ctl-label, tool (+ .on), node, nm, city, nums, pts, pct, neg, dash, near, click,
     hub, total, unit, group (+ .open), gdot, tile (+ .plain, .more, .logo), mag (+ .near),
     sidehint, panel, guide h3/p/.calc
     The mockup's .seg/.switch rules are replaced by the Dash overrides below. */
}

/* ---- Dash 4 overrides: keep these OUTSIDE any @layer ----
   Dash injects its own un-layered CSS, which beats anything inside a Tailwind @layer.
   Dash 4 renders each RadioItems / Checklist option as:
     <div class="seg">                                   (our className)
       <label class="dash-options-list-option [selected]" role="option" aria-selected="…">
         <span class="dash-options-list-option-wrapper"><input type="radio|checkbox" …></span>
         <span class="dash-options-list-option-text">For team</span>
       </label> …
     </div>
   (Verified against the installed dash 4.5.1 bundle. If the browser shows different markup,
   inspect it and adjust the selectors, keeping the same look.) */
.seg { display: flex; height: 2rem; padding: 2px; gap: 0; border: 1px solid var(--color-line-2);
       border-radius: 6px; background: #fff; font-size: 13px; }
.seg .dash-options-list-option { display: flex; align-items: center; margin: 0; padding: 0 8px;
       border-radius: 4px; color: var(--color-ink-2); background: transparent; cursor: pointer; white-space: nowrap; }
.seg .dash-options-list-option:hover:not(.selected) { background: #F3F4F6; }
.seg .dash-options-list-option.selected { background: var(--t-strong); color: #fff; font-weight: 500; }
.seg .dash-options-list-option-wrapper,
.switch-wrap .dash-options-list-option-wrapper,
.switch-wrap .dash-options-list-option-text {            /* visually hidden, still clickable via the label */
       position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
.switch-wrap .dash-options-list-option { position: relative; display: block; width: 32px; height: 18px;
       margin: 0; padding: 0; border-radius: 9999px; background: var(--color-line-2); cursor: pointer; }
.switch-wrap .dash-options-list-option::after { content: ""; position: absolute; left: 2px; top: 2px;
       width: 14px; height: 14px; border-radius: 9999px; background: #fff; transition: left .15s; }
.switch-wrap .dash-options-list-option.selected { background: var(--t-strong); }
.switch-wrap .dash-options-list-option.selected::after { left: 16px; }
.season-error { outline: 2px solid var(--color-neg); border-radius: 6px; }
```
- Use the mockup's CSS **values** exactly: colors, sizes, radii, `color-mix(...)` percentages.
- If `@apply` rejects a class in v4, check it with the Tailwind skill (`check-class`) and write plain CSS instead. Don't drop the style.

### 9.3 Icons
Write two tiny SVG files, using `stroke="#4B515A"` (Dash can't inline SVG easily):
- `assets/icons/guide.svg`: an open book; copy the path from the mockup's Guide button.
- `assets/icons/panel-under.svg`: a rectangle with a lower divider; copy it from the mockup's under-panel button.

### 9.4 Fonts
`config.GOOGLE_FONTS_URL = "https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=DM+Mono:wght@400;500&display=swap"`. Pass it via `Dash(..., external_stylesheets=[GOOGLE_FONTS_URL])`.

### 9.5 Anti-slop rules (from the Chief's references)
- **No:**
  - gradients, glass, blur, glow, drop shadows on boxes, sparkle icons or emoji;
  - colored side-stripe borders;
  - radius above 6 px on boxes;
  - grey text on colored tiles (secondary text on a tinted tile is a darker shade of that tile's own color, as in the mockup).
- Every visible control works, or is visibly disabled.
- Only the hub is prominent.

## 10. Golden numbers

**Data** (these must still pass; they're the existing `tests/test_flows.py`): all v0.0.1 goldens are unchanged, except that the "Other (4)" child no longer exists on the server. It's replaced by:
- `in:NBA` (BOS, 2023-24 → 2025-26, Separate FA on, For team) has **10 children**. The last 4 are Chicago Bulls, Philadelphia 76ers, Orlando Magic and Utah Jazz, and their production sums to **248.3 ± 0.5**.
- `in:Free Agency` has **14 children**; `out:NBA` has **9**; `out:Free Agency` has **7** (shown in full, no merge).

**On screen**, with the default view (Celtics, 2023-24 → 2025-26, For team, Separate FA on):

| Element | Shows |
|---|---|
| Hub | BOSTON / CELTICS, **24,340** production pts |
| Left groups | DRAFT 10,419 pts 42.8% · NBA 8,670 pts 35.6% · FREE AGENCY 5,252 pts 21.6% · OTHER — |
| Right groups | FREE AGENCY 2,657 pts 10.9% · NBA 7,577 pts 31.1% · OTHER 53 pts 0.2% |
| Left NBA tiles (after clicking NBA) | SPURS 3,146 / 12.9% … then **+4 MORE 248 pts 1.0%** |
| Right NBA tiles (after clicking NBA) | 76ERS 3,544 / 14.6% … then **+3 MORE 128 pts 0.5%** |
| Outflow = For next team | right FREE AGENCY 1,653 · NBA 1,960 · OTHER — |

## 11. Tests (the whole test plan; keep it light)

| Test | Where | What |
|---|---|---|
| Existing goldens | `tests/test_flows.py` | keep all of them, except replace `test_in_nba_child_other` with `test_in_nba_full_children` (the §10 data goldens) |
| Children sorted | `tests/test_flows.py` | in every group of the default view, salaried children are in non-increasing production order |
| `top_n` present | `tests/test_flows.py` | `view["params"]["top_n"] == 6` |
| Cache | `tests/test_cache.py` | two identical `cached_flow_view` calls return the **same object** (`is`) |
| Branding: teams | `tests/test_branding.py` | 30 teams; each has `strong`/`tint` matching `^#[0-9A-Fa-f]{6}$`; `city + " " + nick == full`; the logo file exists under `assets/` |
| Branding: conferences | `tests/test_branding.py` | every conference's logo file exists; "ACC", "SEC", "Big Ten" are present |
| Layout ids | `tests/test_layout.py` | walking `app.layout` finds every id in §6 and §7 (team, season-start, season-end, outflow-basis, separate-fa, names, btn-guide, btn-under, close-guide, close-under, flow-map, flow-map-status, flow-view, branding, side-panel, under-panel, guide-body) |
| No old libraries | `tests/test_layout.py` | no `.py` file under `salaries_terminal/` or `app.py` contains `dash_cytoscape` or `dash_mantine_components` |

Plus these command checks (not pytest):
- `uv run pytest -q` → all pass.
- `uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py` → no errors.
- `uv run node --check assets/flowmap.js` → no output, exit 0.
- `uv run npm run build:css`, then `uv run python .kilo/skills/build-tailwind-css-reliably/scripts/tailwindkit.py audit --project .` → no missing classes that matter. Custom component class names showing up as "unknown" is expected; list them, don't chase them.
- **Browser pass** (Phase E): the checklist in `PHASE_E_verify_and_handoff.md`.
