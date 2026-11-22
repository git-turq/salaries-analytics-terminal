"""Generate notebooks/04_how_dash_draws_the_map.ipynb."""

import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}}

SETUP = '''\
import sys
from pathlib import Path
project = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(project))
import pandas as pd
pd.set_option("display.max_columns", 20)
from salaries_terminal.data import load_tables
tables = load_tables()'''

# ---- Helper strings ----

CMP_IMPORT = '''\
from salaries_terminal.flows import compute_flow_view
from salaries_terminal.elements import build_elements
from salaries_terminal.layout import build_layout
from salaries_terminal.config import COLORS, TOP_N_CHILDREN, GAME_SCORE_WEIGHTS'''

DEFAULT_VIEW = '''\
view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
view["team"]["name"], view["team"]["per_1m"], view["team"]["pct"]'''

ELEMS_DEFAULT = '''\
elems = build_elements(view, "Per $1M", {"expanded": None, "focus": None})
len(elems)'''

ELEMS_TABLE = '''\
rows = []
for el in elems:
    d = el["data"]
    if "source" not in d:
        rows.append({
            "id": d.get("id",""),
            "kind": d.get("kind",""),
            "label": d.get("label","")[:40],
            "hx": d.get("hx",""),
            "hy": d.get("hy",""),
            "classes": el.get("classes",""),
        })
pd.DataFrame(rows).round(1)'''

RAW_NODE = '''\
nodes = [el for el in elems if "source" not in el.get("data", {})]
edges  = [el for el in elems if "source" in el.get("data", {})]
print("First node (team):")
nodes[0]'''

RAW_EDGE = '''\
print("First edge (Draft → team):")
edges[0]'''

EXPANDED_EL = '''\
elems_exp = build_elements(view, "Per $1M", {"expanded": "in:NBA", "focus": None})
len(elems_exp)'''

EXPANDED_TABLE = '''\
rows = []
for el in elems_exp:
    d = el["data"]
    if "source" not in d:
        rows.append({
            "id": d.get("id",""),
            "kind": d.get("kind",""),
            "label": d.get("label","")[:50],
            "x": d.get("hx",""),
            "y": d.get("hy",""),
            "classes": el.get("classes",""),
        })
pd.DataFrame(rows).round(1)'''

FOCUS_EL = '''\
elems_foc = build_elements(view, "Per $1M", {"expanded": "in:NBA", "focus": "in:NBA"})
len(elems_foc)'''

FOCUS_TABLE = '''\
rows = []
for el in elems_foc:
    d = el["data"]
    if "source" not in d:
        rows.append({
            "id": d.get("id",""),
            "kind": d.get("kind",""),
            "label": d.get("label","")[:50],
            "x": d.get("hx",""),
            "y": d.get("hy",""),
            "classes": el.get("classes",""),
        })
pd.DataFrame(rows).round(1)'''

EDGE_LABELS = '''\
for el in edges:
    d = el["data"]
    arrow = "->" if d["source"] != "team" else " <-"
    name = d["target"] if d["source"] == "team" else d["source"]
    print(f"  {name:18s} {arrow} team   label={d.get('label', '')!r}")'''

SIM_LAL = '''\
view_lal = compute_flow_view(tables, "LAL", "2023-24", "2025-26", True, "For team")
elems_lal = build_elements(view_lal, "Per $1M", {"expanded": None, "focus": None})
print("Lakers default view — team node label:")
print(elems_lal[0]["data"]["label"])'''

SIM_PCT = '''\
elems_pct = build_elements(view, "% of team", {"expanded": None, "focus": None})
print("Celtics, % of team mode — team node label:")
print(elems_pct[0]["data"]["label"])
print()
print("Inflow group labels:")
for el in elems_pct:
    d = el["data"]
    if d.get("kind") == "group":
        print(f"  {d['id']:20s}  {d['label']}")'''

LAYOUT_WALK = '''\
def walk(comp, indent=0):
    prefix = "  " * indent
    ctype = type(comp).__name__
    mod = type(comp).__module__
    cid = getattr(comp, "id", None)
    cid_str = f"  id={cid!r}" if cid else ""
    print(f"{prefix}{mod}.{ctype}{cid_str}")
    kids = getattr(comp, "children", None)
    if kids is None:
        return
    if isinstance(kids, (list, tuple)):
        for k in kids:
            walk(k, indent + 1)
    else:
        walk(kids, indent + 1)

layout = build_layout()
walk(layout)'''

FLOAT_LINES = '''\
```javascript
// Gentle node drift for the Salaries Analytics Terminal map. See SPEC §13.
(function () {
  function findCy() {
    var root = document.getElementById("flow-map");
    if (!root) return null;
    var all = [root].concat(Array.prototype.slice.call(root.querySelectorAll("div")));
    for (var i = 0; i < all.length; i++) {
      if (all[i]._cyreg && all[i]._cyreg.cy) return all[i]._cyreg.cy;
    }
    return null;
  }

  function tick() {
    try {
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      var cy = findCy();
      if (!cy) return;
      cy.nodes().forEach(function (node) {
        try {
          var hx = node.data("hx");
          if (hx === undefined || hx === null) return;
          if (node.animated()) return;
          var hy = node.data("hy");
          var dx = node.position("x") - hx;
          var dy = node.position("y") - hy;
          if (dx * dx + dy * dy > 400) {
            node.stop(true);
            node.position({ x: hx, y: hy });
          }
          var range = node.data("kind") === "team" ? 3 : 6;
          var tx = hx + (Math.random() * 2 - 1) * range;
          var ty = hy + (Math.random() * 2 - 1) * range;
          var dur = 2500 + Math.floor(Math.random() * 2001);
          node.animate(
            { position: { x: tx, y: ty } },
            { duration: dur, easing: "ease-in-out-sine" }
          );
        } catch (e) {}
      });
    } catch (e) {}
  }
  setInterval(tick, 300);
})();
```'''

# ---- Cells ----

cells = [
    nbf.v4.new_markdown_cell(
        "# 04 · How Dash draws the map\n\n"
        "**What you'll learn:** what a Dash app is, how this app's callbacks connect, "
        "what the map actually receives as data, how expand/focus change the picture, "
        "how the layout tree maps to the screen, what the gentle float does, "
        "and where to change things.\n\n"
        "**Where this fits:**\n"
        "`database → data.py → metrics.py → flows.py → **elements.py → Dash screen**`"
    ),

    nbf.v4.new_code_cell(SETUP),

    nbf.v4.new_markdown_cell(
        "## 1. Dash in one picture\n\n"
        "A **Dash app** is two things working together:\n\n"
        "1. **Layout** — a tree of components (boxes, dropdowns, the map) that the "
        "browser renders. You build it in Python and Dash turns it into HTML/JavaScript.\n"
        "2. **Callbacks** — Python functions that Dash runs automatically when something "
        "changes (a dropdown value, a click). Each callback reads **inputs**, does some "
        "math, and writes **outputs**.\n\n"
        "Here is this app's callback diagram. Arrows show data flow.\n\n"
        "```\n"
        "controls ──► update_view ──► flow-view (Store) ──┐\n"
        "map clicks / Back ──► update_ui_state ──► ui-state (Store) ──┼──► render_map ──► map elements\n"
        "mode toggle ─────────────────────────────────────┘\n"
        "(plus: panel buttons ──► toggle_panels ──► side/under panel styles)\n"
        "```\n\n"
        "**`dcc.Store`** is an invisible cell that holds data between callbacks — "
        "like a scratch cell in a spreadsheet that other cells read from.\n\n"
        "**Client vs server:** the browser draws the screen and runs the float animation. "
        "Python does the math (game scores, grouping, formatting labels). "
        "When you change a dropdown, Dash sends a message to the Python server, "
        "Python runs the callback, and sends back the new values."
    ),

    nbf.v4.new_markdown_cell(
        "## 2. The three libraries\n\n"
        "| Library | What it does here |\n"
        "|---|---|\n"
        "| **Dash** (`dash`) | The app itself and the callback system. `dcc.Store` and `html.Div` come from Dash. |\n"
        "| **Dash Mantine Components** (`dmc`) | The dropdowns (`dmc.Select`), the mode toggle (`dmc.SegmentedControl`), the checkbox, the panels (`dmc.Paper`), the title row. Everything with a polished look. |\n"
        "| **Dash Cytoscape** (`cyto`) | The network map — nodes, edges, positions, styles. `cyto.Cytoscape` is the map component. |"
    ),

    nbf.v4.new_markdown_cell(
        "## 3. What the map actually receives\n\n"
        "The map's data comes from `build_elements(view, mode, ui_state)`. "
        "It returns a list of **elements** — one dict per node and one per edge. "
        "Let's call it for the default view (Celtics, 2023–24 to 2025–26, separate FA on, "
        "\"For team\"), in \"Per $1M\" mode, with nothing expanded."
    ),

    nbf.v4.new_code_cell(CMP_IMPORT),

    nbf.v4.new_code_cell(DEFAULT_VIEW),

    nbf.v4.new_markdown_cell(
        "The team node shows 42.1 per $1M, matching the golden number in the SPEC. "
        "Now let's build the elements."
    ),

    nbf.v4.new_code_cell(ELEMS_DEFAULT),

    nbf.v4.new_markdown_cell(
        "There are 15 elements: 8 nodes (1 team + 4 inflow groups + 3 outflow groups) "
        "and 7 edges (group→team on the left, team→group on the right). "
        "Let's see them as a table."
    ),

    nbf.v4.new_code_cell(ELEMS_TABLE),

    nbf.v4.new_markdown_cell(
        "Notice the classes column: each node has a **kind** (`team` or `group`) plus a "
        "**color class** (`c-team`, `c-draft`, `c-nba`, `c-fa`, `c-else`). "
        "The stylesheet in `styles.py` maps these classes to fill colors and borders. "
        "For example, `.c-draft` fills with `#d1f2e1` (light green).\n\n"
        "Every node carries `hx` and `hy` — its \"home\" position. The float script uses "
        "these to nudge the node around (section 7)."
    ),

    nbf.v4.new_code_cell(RAW_NODE),

    nbf.v4.new_markdown_cell(
        "Each node has three parts:\n"
        "- **`data`**: the payload — `id`, `label`, `kind`, `side`, `group`, `hx`, `hy`.\n"
        "- **`position`**: where Cytoscape places it on screen (`x`, `y`).\n"
        "- **`classes`**: CSS-like class names that the stylesheet uses to style it."
    ),

    nbf.v4.new_code_cell(RAW_EDGE),

    nbf.v4.new_markdown_cell(
        "Edges have `source`, `target`, `width` and — since v0.0.2 — a `label`: "
        "the **season production** (Game Score × games, summed) of the node at the far "
        "end from the team, drawn as a small number in a white box on the line. "
        "Edge thickness also follows that production value: thicker line = bigger number "
        "written on it. Let's list every edge label in the default view."
    ),

    nbf.v4.new_code_cell(EDGE_LABELS),

    nbf.v4.new_markdown_cell(
        "Notice two things. The inflow labels add up to the team's total production "
        "(10,419 + 8,670 + 5,252 = 24,340 — the same number on the team node, line 2), "
        "because every row has exactly one arrival. And the empty Else edge has no label: "
        "it has no salaried rows, so there is nothing to write."
    ),

    nbf.v4.new_markdown_cell(
        "## 4. Expanded view and focus view\n\n"
        "When you click a group node (e.g. \"NBA\"), the app sets `expanded=\"in:NBA\"`. "
        "The map now draws the NBA group's children (the teams players came from) plus "
        "a magnifier button."
    ),

    nbf.v4.new_code_cell(EXPANDED_EL),

    nbf.v4.new_code_cell(EXPANDED_TABLE),

    nbf.v4.new_markdown_cell(
        "There are now 7 more nodes: 7 children (6 named teams + \"Other (4)\") plus "
        "a magnifier (id `mag:in:NBA`, label 🔍). Plus the edges connecting children to "
        "their group. The children sit at x = −640, stacked vertically."
    ),

    nbf.v4.new_markdown_cell(
        "**Focus mode** happens when you click the magnifier. Now the map shows "
        "*only* the focused group, its children, and a **ghost** node that keeps "
        "the visual connection to the team."
    ),

    nbf.v4.new_code_cell(FOCUS_EL),

    nbf.v4.new_code_cell(FOCUS_TABLE),

    nbf.v4.new_markdown_cell(
        "Notice: only the NBA group, its 7 children, and the ghost are left. "
        "The ghost sits at x = −120 (to the right of the group, since it represents the team). "
        "No team node, no other groups. The camera automatically zooms in "
        "(`layout.fit: True`)."
    ),

    nbf.v4.new_markdown_cell(
        "## 5. Call the callbacks as plain Python functions\n\n"
        "The app's callbacks are inner functions inside `register_callbacks(app)` — "
        "we can't import them directly. But they just call `compute_flow_view` and "
        "`build_elements` in sequence. Let's simulate what happens when the user "
        "picks a different team or switches the mode."
    ),

    nbf.v4.new_markdown_cell(
        "**\"User picks the Lakers\"** — same parameters, different team."
    ),

    nbf.v4.new_code_cell(SIM_LAL),

    nbf.v4.new_markdown_cell(
        "The label now says \"Los Angeles Lakers\" with the Lakers' per-$1M number. "
        "The callback did `compute_flow_view(tables, \"LAL\", ...)` and then "
        "`build_elements(view, \"Per $1M\", ...)` — the same two functions we called."
    ),

    nbf.v4.new_markdown_cell(
        "**\"User switches to % of team mode\"** — same view, different mode."
    ),

    nbf.v4.new_code_cell(SIM_PCT),

    nbf.v4.new_markdown_cell(
        "The team label still shows \"per $1M\" (the team never shows a percentage), "
        "but the groups now show percentages like \"44.8%\" instead of \"36.9 per $1M\". "
        "The render_map callback calls `build_elements(view, \"% of team\", ui_state)` "
        "and returns the new elements."
    ),

    nbf.v4.new_markdown_cell(
        "## 6. The layout tree\n\n"
        "`build_layout()` returns the component tree. Let's walk it and print every "
        "component with its type and `id` (if any), indented by nesting level."
    ),

    nbf.v4.new_code_cell(LAYOUT_WALK),

    nbf.v4.new_markdown_cell(
        "This is the whole page structure. Compare it to the SPEC's ASCII diagram:\n"
        "- `dmc.MantineProvider` wraps everything (required for DMC 3).\n"
        "- The root `Div` is `height: 100vh` — one fixed screen.\n"
        "- The title row (`dmc.Group`) has the title and two panel-toggle buttons.\n"
        "- The columns `Div` has two children: the left column (flex: 1, 70%) and "
        "`side-panel` (30%, hidden by default).\n"
        "- The left column has the `main-panel` Paper (flex: 7, 70% height) and "
        "`under-panel` (flex: 3, 30% height, hidden by default).\n"
        "- Inside the main panel: three control rows, then the map (`flow-map`).\n"
        "- Three `dcc.Store` components sit at the bottom — invisible data holders."
    ),

    nbf.v4.new_markdown_cell(
        "## 7. The gentle float\n\n"
        "`float.js` is a plain JavaScript file in the `assets/` folder. "
        "Dash serves every file in `assets/` to the browser automatically — no Python "
        "import needed.\n\n"
        "**What it does:** every 300 milliseconds, it finds the Cytoscape instance, "
        "and for each node that has `hx`/`hy` data (every node except the magnifier and ghost), "
        "it animates the node to a random position within ±6 pixels of home "
        "(±3 for the team node). The animation takes 2.5–4.5 seconds with an ease-in-out "
        "curve, so nodes drift slowly.\n\n"
        "If a node is more than 20 pixels from home (e.g. right after Dash re-rendered it), "
        "it snaps back before animating. If the user's OS requests reduced motion, "
        "the script does nothing.\n\n"
        "It never touches the numbers. It only changes the `position` on screen.\n\n"
        "Here is the full script (48 lines):"
    ),

    nbf.v4.new_markdown_cell(FLOAT_LINES),

    nbf.v4.new_markdown_cell(
        "**The hover grow (`hover.js`, added in v0.0.2)** — also browser-only, also in "
        "`assets/`. On every mouse move it finds the ONE *clickable* node (groups, the "
        "🔍 magnifier, the focus-mode ghost — clicking the team or a child does nothing) "
        "closest to the cursor, and only when the cursor is on it or within 18 screen "
        "pixels of its edge, it adds the class `near`. `styles.py` then makes `.near` "
        "nodes about 10% bigger with a slightly thicker border, and `float.js` pauses "
        "that node's drift so it holds still while you aim at it. Move the cursor away "
        "and everything reverts. It never touches the numbers — it only adds and removes "
        "a CSS-like class."
    ),

    nbf.v4.new_markdown_cell(
        "## 8. \"How to change things\" cheat-sheet\n\n"
        "| I want to… | Change this file / constant |\n"
        "|---|---|\n"
        "| Change the default team or season window | `config.py`: `DEFAULT_TEAM`, `DEFAULT_START`, `DEFAULT_END` |\n"
        "| Change node/edge colors | `styles.py` (the `STYLESHEET` list) and `config.py` (`COLORS` dict) |\n"
        "| Change node spacing (distance between groups, children) | `elements.py`: the `_stack` gap arguments — 120 for groups, 90 for children, x offsets at ±320, ±640, ±105 for magnifier |\n"
        "| Show more or fewer top children before \"Other\" | `config.py`: `TOP_N_CHILDREN` (currently 6) |\n"
        "| Change the drift speed or range | `assets/float.js`: the `setInterval` period (300 ms), `range` (6 for most nodes, 3 for team), duration range (2500–4500 ms) |\n"
        "| Change the hover distance (how close the cursor must be) | `assets/hover.js`: `NEAR_PX` (currently 18 screen pixels) |\n"
        "| Change which nodes grow on hover | `assets/hover.js`: the `CLICKABLE` map (currently group, magnifier, ghost — add `team: true` or `child: true` to include them) |\n"
        "| Change the formula (Game Score weights, per $1M, percent) | `metrics.py`: `GAME_SCORE_WEIGHTS` dict, `per_million()`, `percent_of()` |"
    ),
]

nb.cells = cells

import os
os.makedirs("dev", exist_ok=True)
nbf.write(nb, "notebooks/04_how_dash_draws_the_map.ipynb")
print("Written notebooks/04_how_dash_draws_the_map.ipynb")