# v0.0.2: Three small tweaks (one phase: 2 parallel builders + 1 tester)

**To:** the Senior Software Engineer. **From:** the Technical PM, for the Chief of Design. **Date:** 2026-11-22.
**Needs:** v0.0.1 finished (all phases 0–5). **Read first:** this file in full, then `instructions/00_START_HERE.md` (process, standing rules, Git rule, report template). The rules there still apply unchanged.
**This file amends `SPEC_v0.0.1.md`.** Where they disagree, **this file wins**. Everything not mentioned here stays exactly as in v0.0.1.

## The three tweaks, in the Chief's words and in ours

| # | The Chief asked | What it means precisely |
|---|---|---|
| 1 | "When my cursor goes near a node, I want the node to expand like it knows I'm about to click on it." | A **clickable** node gets slightly bigger when the cursor comes **near** it (on it, or within 18 screen pixels of its edge). It shrinks back when the cursor moves away. The cursor becomes a pointer. This is a hover *grow*, **not** expanding the node's children, and **not** a tooltip. |
| 2 | "I want the arrows to show values … total production points that node produced for the team … keep the arrows simple." | Every edge gets a small plain number label: the **season production** (Game Score × games, summed) of the node at the far end of the edge. |
| 3 | "I want the team name to show two numbers, total production points, and per $1 paid in salary." | The team node shows **three lines**: the team name, its total production points, and its per $1M figure. |

**Our interpretations. The Chief may overrule any of these after seeing them; each is a one-line change:**

- **(1) Only clickable nodes grow:** groups, the 🔍 magnifier and the focus-mode ghost. The team node and child nodes do nothing when clicked, so growing them would falsely suggest a click does something. *To make every node grow, delete the `CLICKABLE` check in `hover.js`.*
- **(2) Production on edges counts salaried rows only**, the same rows behind every other number since v0.0.1. That way the inflow edge labels add up exactly to the team's total (10,419 + 8,670 + 5,252 = 24,340 for the Celtics default view).
- **(2) Edge thickness now follows production**, the number written on the line, instead of the node's per-$1M or % value. A thick line now means a big number on that line. *To revert, scale widths by the node's displayed value again, as in v0.0.1.*
- **(2) With Outflow = "For next team"**, outflow edges show the production the departed players gave their **next** team. That is what those outflow nodes measure in that mode.
- **(3) "Per $1 paid in salary" is read as per $1M**, matching every other node. Per single dollar would be 0.000042 for the Celtics, which is unreadable.

---

## Exact changes

### Change A: edge labels and production-based width (`elements.py`, `styles.py`)

1. **New helper** in `elements.py`:
   ```python
   def _fmt_production(v):
       """Whole production points with thousands separators; '' when there is no value."""
       return "" if v is None else f"{v:,.0f}"
   ```
2. **`_edge(...)`** gains a `label` argument and puts it in `data`:
   `"data": {"id": ..., "source": ..., "target": ..., "width": width, "label": label}`
3. **Every edge** that leads to or from a group or child node gets `label=_fmt_production(node["production"])`, where `node` is the group or child at the far end from the team. That covers:
   - group edges in `_build_base`;
   - child edges in `_build_expanded` and `_build_focus`.
   - **Focus-mode ghost edge:** label = the focused group's production.
4. **Widths:** in all three builders, compute `_widths(...)` from each tier's `production` values instead of `_get_value(..., mode)`. Edge classes (`empty` / `negative`) also follow production: `_edge_classes(node["production"])`. **Node** classes stay based on the displayed value (unchanged).
5. **`styles.py`:** extend the existing `"edge"` rule with:
   ```python
   "label": "data(label)",
   "font-size": "10px",
   "color": "#495057",
   "text-background-color": "#ffffff",
   "text-background-opacity": 0.85,
   "text-background-padding": "2px",
   ```
   No rotation, no arrows-on-labels, nothing else. "Keep the arrows simple." (These properties were rendered and checked by the PM on the pinned versions: the labels sit centered on the line in a small white box.)

### Change B: team node shows production + per $1M (`elements.py`, `styles.py`)

1. The team label, in **both** modes (the team still never shows %):
   ```python
   team_label = f"{team['name']}\n{_fmt_production(team['production'])} production pts\n{_fmt_value(team, 'Per $1M')}"
   ```
   Example: `Boston Celtics\n24,340 production pts\n42.1 per $1M`. If production is None, show `—` in place of the number.
2. `styles.py`, rule `.team`: `"height": 80` → `"height": 92`. Three lines at 13px fit in 200 × 92 (checked by the PM).

### Change C: hover grow (`assets/hover.js` new; `styles.py`; `assets/float.js` small edit)

1. **`styles.py`:** add these rules **after** `.magnifier` and `.ghost`, so they win:
   ```python
   {"selector": ".group.near", "style": {"width": 176, "height": 64, "border-width": 2.5}},
   {"selector": ".magnifier.near", "style": {"width": 36, "height": 36, "border-width": 2.5}},
   {"selector": ".ghost.near", "style": {"width": 143, "height": 33, "border-width": 2.5}},
   ```
   (+10% size and a slightly thicker border.)

2. **`assets/hover.js`** (new file; Dash serves it automatically like `float.js`). The PM prototyped this exact logic on the pinned versions, and it was verified:
   - the `near` class is set when the cursor is just outside a node's edge;
   - the node grows to its `.near` size and shrinks back on leave;
   - the cursor becomes a pointer;
   - the team node is untouched.

   ```js
   // Hover grow for the Salaries Analytics Terminal map. See TWEAKS_v0.0.2 Change C.
   // Adds class "near" to the ONE clickable node closest to the cursor, if the cursor is
   // on it or within NEAR_PX screen pixels of its edge. styles.py makes ".near" nodes ~10% bigger.
   (function () {
     var NEAR_PX = 18;
     var CLICKABLE = { group: true, magnifier: true, ghost: true };  // team/child clicks do nothing

     function findCy() {  // same lookup as float.js
       var root = document.getElementById("flow-map");
       if (!root) return null;
       var all = [root].concat(Array.prototype.slice.call(root.querySelectorAll("div")));
       for (var i = 0; i < all.length; i++) {
         if (all[i]._cyreg && all[i]._cyreg.cy) return all[i]._cyreg.cy;
       }
       return null;
     }

     function clearNear(cy) {
       cy.nodes(".near").removeClass("near");
       cy.container().style.cursor = "";
     }

     function onMove(evt) {
       try {
         var cy = evt.cy, p = evt.position;          // p is in map coordinates
         var pad = NEAR_PX / cy.zoom();               // convert screen px to map units
         var best = null, bestD = Infinity;
         cy.nodes().forEach(function (n) {
           if (!CLICKABLE[n.data("kind")]) return;
           var b = n.boundingBox({ includeLabels: false });
           var dx = Math.max(b.x1 - p.x, 0, p.x - b.x2);
           var dy = Math.max(b.y1 - p.y, 0, p.y - b.y2);
           var d = Math.sqrt(dx * dx + dy * dy);      // 0 when the cursor is on the node
           if (d <= pad && d < bestD) { best = n; bestD = d; }
         });
         cy.nodes(".near").not(best || cy.collection()).removeClass("near");
         if (best) { best.addClass("near"); cy.container().style.cursor = "pointer"; }
         else { cy.container().style.cursor = ""; }
       } catch (e) { /* hover must never break the page */ }
     }

     // Attach once per Cytoscape instance; re-check because Dash can re-create it.
     setInterval(function () {
       try {
         var cy = findCy();
         if (!cy || cy.scratch("_hoverBound")) return;
         cy.scratch("_hoverBound", true);
         cy.on("mousemove", onMove);
         cy.on("mouseout", function (e) { if (e.target === cy) clearNear(cy); });
       } catch (e) {}
     }, 500);
   })();
   ```
   Notes:
   - When Dash redraws the map (after a click or a control change), it replaces the classes, so a `near` class disappears with the redraw. That is fine: it comes back on the next mouse move.
   - Clicks are unaffected; the hover only adds and removes a class.

3. **`assets/float.js`**, two small edits so the drift and the hover don't fight:
   - in the per-node check, also skip hovered nodes. The node holds still while the cursor is near it, which makes it easier to click:
     `if (node.animated() || node.hasClass("near")) return;`
   - add `queue: false` to the `node.animate(...)` options:
     `{ duration: dur, easing: "ease-in-out-sine", queue: false }`.
     This keeps the drift out of Cytoscape's per-node animation queue, so it never delays a size change.

4. **Smoothness (try it; keep it only if it works).** The grow above is **instant**: proven to work, and acceptable. To make it smooth, add to the base `"node"` rule in `styles.py`:
   ```python
   "transition-property": "width height border-width",
   "transition-duration": 0.12,
   ```
   Then check in a **visible**, focused browser window. Hidden or background tabs throttle animations, which made the PM's own timing test inconclusive. Hover near a drifting group node:
   - it should grow smoothly within about a tenth of a second;
   - it should shrink back just as fast when you leave.

   **If it lags, grows late, or doesn't grow at all, remove those two lines** and keep the instant version. Write in BUILD_LOG which one you kept.

---

## Who builds what

```
 Senior: read ──┬── Junior L: Changes A + B (elements.py, styles.py) ──┬── Junior T: tests + browser checks ── Senior: notebook 04, README, commit, report
                └── Junior H: Change C   (hover.js, float.js) ──────────┘
```

`styles.py` belongs to **Junior L only**. Change C's three `.near` rules and the optional transition (C.1 and C.4) are therefore done by **L** as well. H must not touch `styles.py`.

### Junior brief L: edge labels, team label, styles

> **You own:** `salaries_terminal/elements.py`, `salaries_terminal/styles.py`.
> **Read first:** this file's "Exact changes" A, B and C.1. Then read the current `elements.py` (helpers `_edge`, `_widths`, `_edge_classes`, `_build_base`, `_build_expanded`, `_build_focus`).
> **Do:** Change A, Change B, Change C.1 exactly as written. Leave C.4 (the smooth transition) to the Senior.
> **Self-check:**
> ```
> PYTHONIOENCODING=utf-8 uv run python dev/print_elements.py
> ```
> For the default view (BOS, 2023-24 → 2025-26, separate FA on, For team):
> - inflow edge labels: Draft **10,419**, NBA **8,670**, Free Agency **5,252**, Else **''**;
> - outflow edge labels: Free Agency **2,657**, NBA **7,577**, Else **53**;
> - team label line 2: **24,340 production pts**.
>
> Report them, then run `uv run pytest -q`. Existing tests should still pass. Report any that fail; don't change tests.

### Junior brief H: hover grow

> **You own:** `assets/hover.js` (new), `assets/float.js`.
> **Read first:** this file's Change C.2 and C.3, and the current `assets/float.js`.
> **Do:** create `hover.js` exactly as given (keep the comments), and make the two `float.js` edits.
> **Check:** `uv run app.py`, then open http://127.0.0.1:8050 in a visible browser window.
> - The cursor becomes a pointer near a group node.
> - In the browser console:
>   ```js
>   [...document.querySelectorAll('#flow-map, #flow-map div')].find(d => d._cyreg)._cyreg.cy.nodes('.near').map(n => n.id())
>   ```
>   lists that node while you hover just outside its edge, and `[]` when you move away.
> - The team node never appears there.
> - Clicking still expands and collapses.
> - No console errors.
>
> (The visible size change needs L's styles. If L isn't finished, say so; the class test is enough for you.)

### Junior brief T: tests and browser checks (after L and H report done)

> **You own:** `tests/test_elements.py` (add tests only). Never edit app code.
> **Add these tests**, using the default view and the existing helpers:
> 1. Inflow edge labels are `{"in:Draft": "10,419", "in:NBA": "8,670", "in:Free Agency": "5,252", "in:Else": ""}`, keyed by edge source.
> 2. Outflow edge labels ("For team") are `{"out:Free Agency": "2,657", "out:NBA": "7,577", "out:Else": "53"}`, keyed by edge target.
> 3. With "For next team": outflow NBA **"1,960"**, Free Agency **"1,653"**.
> 4. Expanded `in:NBA`: the San Antonio Spurs edge label is **"3,146"** and the "Other (4)" edge label is **"248"**.
> 5. The team label contains `"24,340 production pts"` and `"42.1 per $1M"` in **both** modes, and no `"%"` in "% of team" mode.
>
> Run `uv run pytest -q` and `check-app`. Then, in a visible browser at 1440×900:
>
> | # | Check | Expected |
> |---|---|---|
> | a | First load | Team node reads "Boston Celtics / 24,340 production pts / 42.1 per $1M", fully inside its box. |
> | b | Edges | Small numbers in white boxes on every line. Draft's line is now the thickest inflow line. |
> | c | "% of team" | Node labels switch to %. Edge numbers and team node stay the same. |
> | d | Move the cursor near NBA (just outside its edge) | NBA grows, the cursor is a pointer, NBA stops drifting. Move away: it shrinks and resumes drifting. |
> | e | Near the team node / a child node | Nothing grows. |
> | f | Expand NBA, hover 🔍, click it; in focus mode hover the ghost | The 🔍 and the ghost grow. Child edges show numbers. The ghost edge shows the group's production. |
> | g | Click everything as in v0.0.1 (expand, collapse, Back) | Works as before. |
> | h | Console | No errors. |
>
> Report ✓/✗ for each and a screenshot of **a/b** and **d**.

### Senior: close

1. Try Change C.4 (smooth transition) yourself in a visible browser, keep or drop it, and log the decision.
2. **Notebook 04:** in the elements section, add one markdown + one code cell showing an edge's new `label`, and one short paragraph on `hover.js` (browser-only, adds the class `near`, `styles.py` makes it bigger). Update the "How to change things" table:
   - "hover distance → `NEAR_PX` in `hover.js`";
   - "which nodes grow → `CLICKABLE` in `hover.js`".

   Re-run via its `dev/make_notebook_04.py` if you edit the generator, then:
   ```
   uv run jupyter nbconvert --to notebook --execute --inplace notebooks/04_how_dash_draws_the_map.ipynb
   ```
3. **README:** one line each for the three tweaks under "What you're looking at".
4. `uv run pytest -q` and `check-app` pass. Update BUILD_LOG. Commit `v0.0.2: hover grow, edge production labels, team production` (Git rule: if git refuses, skip, log, never configure identity).
5. Report to the Chief with the template. **Ask them to judge:**
   - the hover distance and grow size;
   - whether thicker-means-more-production reads well;
   - whether they want team and child nodes to grow too.

## Done when

- T's 5 tests pass and checks a–h are ✓;
- `check-app` passes;
- notebook 04 re-executes cleanly;
- the report is sent.
