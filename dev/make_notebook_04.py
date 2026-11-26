"""Generate notebooks/04_how_dash_draws_the_map.ipynb (v0.0.3)."""

import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}}

SETUP = """\
import sys
from pathlib import Path
project = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(project))
import pandas as pd
pd.set_option("display.max_columns", 20)
from salaries_terminal.data import load_tables
tables = load_tables()"""

# ---- Cell code strings ----

CACHED_CALL = """\
from salaries_terminal.cache import cached_flow_view
from salaries_terminal.config import TOP_N_CHILDREN
import time

view = cached_flow_view("BOS", "2023-24", "2025-26", True, "For team")
print(f"Called cached_flow_view(...) for default view")
print(f"Team: {view['team']['name']}")
print(f"Hub production: {view['team']['production']:,.0f} pts")
print(f"top_n = {view['params']['top_n']}")
print(f"inflow groups: {[g['label'] for g in view['inflow']]}")
print(f"outflow groups: {[g['label'] for g in view['outflow']]}")"""

CACHE_TIME = """\
t0 = time.perf_counter()
v1 = cached_flow_view("BOS", "2023-24", "2025-26", True, "For team")
t1 = time.perf_counter()
v2 = cached_flow_view("BOS", "2023-24", "2025-26", True, "For team")
t2 = time.perf_counter()
print(f"First call:  {t1-t0:.3f} s")
print(f"Second call: {t2-t1:.3f} s (cached)")
print(f"Same object? {v1 is v2}")"""

SHOW_GROUP = """\
nba_in = [g for g in view["inflow"] if g["label"] == "NBA"][0]
print("NBA inflow group (first child for brevity):")
for k in ("key", "label", "production", "salary", "per_1m", "pct"):
    print(f"  {k}: {nba_in[k]}")
print(f"  children count: {len(nba_in['children'])}")"""

SHOW_TILE = """\
tile = nba_in["children"][0]
print("First NBA child (tile):")
for k in ("label", "production", "salary", "pct", "rows"):
    print(f"  {k}: {tile[k]}")"""

BRANDING_CALL = """\
from salaries_terminal.branding import get_branding
branding = get_branding()
bos = branding["teams"]["BOS"]
print(f"BOS branding: {bos}")
print(f"by_full for 'San Antonio Spurs': {branding['by_full']['San Antonio Spurs']}")"""

CLIENTSIDE_LINES = """\
# Print the key callback registrations from callbacks.py
cb_path = Path(project) / "salaries_terminal" / "callbacks.py"
lines = open(cb_path).read().split("\\n")
for i, line in enumerate(lines):
    if "@app.callback" in line or "app.clientside_callback" in line:
        if "toggle_panels" in line or "update_guide" in line:
            continue   # skip the simpler ones, show only update_view and render_map
        for j in range(i, min(i + 10, len(lines))):
            print(lines[j])
        print("---")"""

LAYOUT_IDS = """\
from salaries_terminal.layout import build_layout

layout = build_layout()

def collect_ids(comp, ids):
    cid = getattr(comp, "id", None)
    if cid:
        ids.append(cid)
    kids = getattr(comp, "children", None)
    if kids is None:
        return
    if isinstance(kids, (list, tuple)):
        for k in kids:
            collect_ids(k, ids)
    else:
        collect_ids(kids, ids)

found = []
collect_ids(layout, found)
for cid in sorted(found, key=str):
    print(cid)"""

# ---- Cells ----

cells = [
    nbf.v4.new_markdown_cell(
        "# 04 · How Dash draws the map\n\n"
        "**What you'll learn:** what a Dash app is, how this app's callbacks connect, "
        "what the browser receives as data, why the drawing moved into the browser, "
        "how Tailwind CSS works here, and where to change things.\n\n"
        "**Where this fits:**\n"
        "`database → data.py → metrics.py → flows.py → **Dash screen**`"
    ),

    nbf.v4.new_code_cell(SETUP),

    nbf.v4.new_markdown_cell(
        "## 1. The page is built from plain Dash pieces\n\n"
        "In v0.0.3, the whole page is built from **plain Dash HTML components** "
        "(`dash.html`) and **core components** (`dash.dcc`) — no other UI "
        "libraries.\n\n"
        "The layout function `build_layout()` returns one big `html.Div` tree. "
        "Let's walk it and collect every component that has an `id` — these "
        "are the parts Dash connects callbacks to."
    ),

    nbf.v4.new_code_cell(LAYOUT_IDS),

    nbf.v4.new_markdown_cell(
        "Every control (team dropdown, seasons, outflow radio, Separate FA "
        "checkbox, Names radio), both panels, the guide body, the three stores "
        "(`flow-view`, `branding`, `flow-map-status`), and the map div "
        "(`flow-map`). The top bar title and the \"production flow\" h1 have no "
        "id — they're just static text."
    ),

    nbf.v4.new_markdown_cell(
        "## 2. Controls → `update_view` → the FlowView\n\n"
        "When the user changes a control (team, seasons, Separate FA, Outflow), "
        "Dash runs the Python callback `update_view`. That calls "
        "`cached_flow_view(...)` — a function wrapped with `@lru_cache` so "
        "repeated calls with the same arguments are instant.\n\n"
        "Let's call it and see what it returns."
    ),

    nbf.v4.new_code_cell(CACHED_CALL),

    nbf.v4.new_markdown_cell(
        "The FlowView is a plain dict — it goes straight into "
        "`dcc.Store(id=\"flow-view\")` as JSON, readable by both Python "
        "callbacks and the browser. It contains everything the map needs: "
        "hub numbers, groups, children, and params."
    ),

    nbf.v4.new_code_cell(CACHE_TIME),

    nbf.v4.new_markdown_cell(
        "The second call returns the **same object** (the cache hit) in "
        "under a millisecond. That's why toggling controls feels instant "
        "once a view has been computed.\n\n"
        "The view is stored in `dcc.Store(\"flow-view\")` — an invisible "
        "component that holds JSON data between callbacks, like a scratch "
        "cell in a spreadsheet."
    ),

    nbf.v4.new_markdown_cell(
        "## 3. What the browser receives\n\n"
        "The FlowView is serialized as JSON and sent to the browser via "
        "`dcc.Store`. The browser-side `flowmap.js` reads it and draws "
        "everything.\n\n"
        "### Hub numbers"
    ),

    nbf.v4.new_code_cell("""\
print(f"Hub: {view['team']['name']}")
print(f"  production: {view['team']['production']:,.0f} pts")
print(f"  per_1m: {view['team']['per_1m']}")
print(f"  excluded_no_salary: {view['team']['excluded_no_salary']}")"""),

    nbf.v4.new_markdown_cell("### One group"),

    nbf.v4.new_code_cell(SHOW_GROUP),

    nbf.v4.new_markdown_cell(
        "The group has a key (`in:NBA`), a label, summed production and "
        "salary, per-$1M efficiency, % of team, and a list of children."
    ),

    nbf.v4.new_markdown_cell("### One tile (child)"),

    nbf.v4.new_code_cell(SHOW_TILE),

    nbf.v4.new_markdown_cell(
        "Each tile carries its own numbers. The browser draws them as small "
        "boxes with the team logo, city, nickname, pts and %."
    ),

    nbf.v4.new_markdown_cell(
        "### Branding\n\n"
        "A separate store (`dcc.Store(id=\"branding\")`) holds team colors "
        "and logo URLs. This is static data — it never changes between views."
    ),

    nbf.v4.new_code_cell(BRANDING_CALL),

    nbf.v4.new_markdown_cell(
        "The `flowmap.js` script reads both `flow-view` and `branding` "
        "to draw the map: team colors from `branding.teams.BOS`, and "
        "conference logos from `branding.conferences`."
    ),

    nbf.v4.new_markdown_cell(
        "## 4. Why the drawing moved into the browser\n\n"
        "In v0.0.2, the map was drawn on the server: Python computed every "
        "node position and sent them to the browser. "
        "That worked, but:\n\n"
        "- **The float** — nodes drift ±4 px (hub ±2 px) every animation "
        "frame, about 60 times a second. A Python callback can't do that: "
        "each callback round-trips to the server (~50-200 ms).\n"
        "- **The bands** that connect the hub to groups must follow the "
        "drifting nodes every frame. Same problem.\n"
        "- **Clicks** (opening a group, expanding \"+k more\", focusing with "
        "the magnifier) should feel instant — zero server round-trip.\n\n"
        "**Spreadsheet analogy:** Python is the model sheet that calculates "
        "all the numbers (game scores, group sums, percentages). The browser "
        "is the screen that redraws the chart every time a cell changes — "
        "you don't send the chart data back to the spreadsheet engine to "
        "redraw the pixels.\n\n"
        "The solution: a **clientside callback**. Here's how it's registered:"
    ),

    nbf.v4.new_code_cell(CLIENTSIDE_LINES),

    nbf.v4.new_markdown_cell(
        "The `render_map` callback is a `ClientsideFunction` — it runs entirely "
        "in the browser. When `flow-view` changes (new numbers) or `names` "
        "changes (full/nickname toggle), Dash sends the data straight to "
        "`flowmap.js`, which redraws the DOM inside `#flow-map`. No Python "
        "involved.\n\n"
        "The function (`sat.render_map` in JS) returns an empty string — it "
        "only draws into the `#flow-map` div directly. The dummy output "
        "`flow-map-status` just tells Dash the callback finished.\n\n"
        "We can't run JavaScript in this notebook, but you can open "
        "`assets/flowmap.js` to read the full script."
    ),

    nbf.v4.new_markdown_cell(
        "## 5. Tailwind CSS\n\n"
        "The class names you see in `layout.py` (like `bg-canvas`, `font-sans`, "
        "`text-ink`, `w-[230px]`) are Tailwind CSS utility classes. They're not "
        "built in — they're scanned from the `.py` and `.js` files at build time "
        "by the Tailwind compiler and turned into a single CSS file at "
        "`assets/tailwind.css`.\n\n"
        "Build command: `uv run npm run build:css` → runs "
        "`tailwindcss -i ./src/input.css -o ./assets/tailwind.css --minify`.\n\n"
        "Dash loads every `.css` file in `assets/` automatically, so no "
        "import is needed. If you add a new class name in a `.py` or `.js` "
        "file, you must rebuild the CSS before it works in the browser."
    ),

    nbf.v4.new_markdown_cell(
        "## 6. \"How to change things\" cheat-sheet\n\n"
        "| I want to… | Change this file / constant |\n"
        "|---|---|\n"
        "| Change a team's color | `salaries_terminal/branding/team_colors.json` |\n"
        "| Change a group's pastel (Draft / NBA / Free Agency / Other) | `src/input.css`: the `:root` block (`--g-draft`, `--g-nba`, etc.), then rebuild the CSS |\n"
        "| Change the Guide panel's wording | `salaries_terminal/guide.py`: the `build_guide` function |\n"
        "| Show more/fewer tiles before \"+k more\" | `config.py`: `TOP_N_CHILDREN` (currently 6) |\n"
        "| Change the default team or season window | `config.py`: `DEFAULT_TEAM`, `DEFAULT_START`, `DEFAULT_END` |\n"
        "| Change the float drift speed or range | `assets/flowmap.js`: the `requestAnimationFrame` loop — range ±4 px (hub ±2), 5-8 s sine periods |\n"
        "| Change the formula (Game Score weights, per $1M, percent) | `metrics.py`: `GAME_SCORE_WEIGHTS`, `per_million()`, `percent_of()` |\n"
        "| Change the map layout (spacing, positions) | `assets/flowmap.js`: the `build` function and its position constants |"
    ),
]

nb.cells = cells

nbf.write(nb, "notebooks/04_how_dash_draws_the_map.ipynb")
print("Written notebooks/04_how_dash_draws_the_map.ipynb")