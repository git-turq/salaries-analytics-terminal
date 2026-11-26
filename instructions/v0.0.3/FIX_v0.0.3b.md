# FIX v0.0.3b: start with every group closed

**To:** the Senior Software Engineer. One tiny change, one junior (or you directly: it's one edit). No git. Output-limit rules from `RESUME_HERE_v0.0.3.md` apply.

**The Chief's request:** when the app opens, and whenever a control changes the view, show the overview: the hub plus the closed groups on both sides, with **no tiles**. The user clicks a group to open it. (Until now the NBA group opened on each side by default.)

## Change (`assets/flowmap.js`, about lines 292–297)
Inside `if (state.viewSig !== viewSig) { ... }`, replace the whole `var first = function(gs) {...};` block **and** the line after it:
```js
state.open = { in: first(view.inflow), out: first(view.outflow) };
```
with:
```js
state.open = { in: null, out: null };   // start on the overview; the user opens groups (FIX_v0.0.3b)
```
Keep `state.more = {}` and `state.focus = null` as they are. Nothing else changes: clicking a group still opens it, and Names still keeps whatever is open.

## Check
- `uv run node --check assets/flowmap.js` → exit 0.
- No CSS rebuild needed (no new classes).
- Append `### Fix v0.0.3b` to `docs/BUILD_LOG.md` (one line), then ask the Chief to refresh and confirm the map opens with all groups closed.
