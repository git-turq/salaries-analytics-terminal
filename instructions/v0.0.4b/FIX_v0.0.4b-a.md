# FIX v0.0.4b-a: per-$1M line spills out of its box

**To:** the Senior Software Engineer. Tiny fix: one junior, two files. No git. Output-limit rules as before.

**What the Chief sees:** in per $1M mode, a long line like **"100.9 per $1M  5.2× team"** (Celtics, left Free Agency) is wider than the box. It wraps into two broken columns and spills over the bottom edge. Tiles are narrower than groups (the logo takes space), so any large value can trigger it.

## Fix
1. **`assets/flowmap.js`, `nums()` (about line 61):** shorten the label:
   ```js
   var first = p1m !== null && p1m !== undefined ? p1m.toFixed(1) + "/$1M" : "";
   ```
   It now reads "100.9/$1M  5.2× team". Leave the ratio text (`× team`) and the hub's "per $1M · team rate" as they are.
2. **`src/input.css`:** the numbers line must never wrap.
   - Change `.node .nums` to `@apply mt-1 flex items-baseline gap-2 whitespace-nowrap font-mono text-[12px];`, i.e. `gap-2.5` → `gap-2` plus `whitespace-nowrap`.
   - Add `.node .nums > span { flex: none; }` in the same layer.
   - Then `uv run npm run build:css`.

3. **No green for "above team"; bold only (the Chief's request).** In `src/input.css`, change the existing un-layered rule:
   ```css
   .node .pct.above { color: var(--color-ink); font-weight: 700; }
   ```
   It was team color + 600. Leave `.pct.below` as it is (grey, normal weight). "Above the team rate" then reads as **bold black**; "below" reads as plain grey.

## Junior H1 (builder)
> **Junior brief H1**
> You own: `assets/flowmap.js`, `src/input.css`. Apply the three changes in `instructions/v0.0.4b/FIX_v0.0.4b-a.md` exactly; change nothing else.
> Then report the last lines of `uv run npm run build:css`, `uv run node --check assets/flowmap.js` and `uv run pytest -q`.

## Check
Append `### Fix v0.0.4b-a` to BUILD_LOG (one line). Then ask the Chief to refresh, turn **per $1M** on, and look at:
- Celtics, left Free Agency;
- the other boxes the Chief flagged, in a view with a 3-digit team rate (team 102.0 per $1M):
  - left Free Agency "376.3 … 3.7× team";
  - left Other "369.3 … 3.6× team";
  - right Free Agency "189.6 … 1.9× team";
  - right Other "209.4 … 2.1× team";
- a few opened groups with big values.

Each box's numbers should sit on one line, inside the box. Ratios above 1× should be **bold black, not green**.

**Why this covers every case:** the longest realistic line is now something like "1234.5/$1M  12.3× team", about 21 monospace characters. That's about 150 px at 12 px, and a group box has about 165 px of room inside its padding. Tile numbers are 11 px, which leaves even more margin.
