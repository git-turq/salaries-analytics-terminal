"""Print elements for the default view in both modes for self-check."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from salaries_terminal.data import load_tables
from salaries_terminal.flows import compute_flow_view
from salaries_terminal.elements import build_elements

tables = load_tables()
view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")

# Per $1M mode
elems_per = build_elements(view, "Per $1M", {"expanded": None, "focus": None})
print("=== Per $1M mode ===")
for el in elems_per:
    d = el["data"]
    if "source" in d:
        continue
    print(f"  {d['id']:30s}  label={d['label']!r}  classes={el.get('classes','')}")

print()

# % of team mode
elems_pct = build_elements(view, "% of team", {"expanded": None, "focus": None})
print("=== % of team mode ===")
for el in elems_pct:
    d = el["data"]
    if "source" in d:
        continue
    print(f"  {d['id']:30s}  label={d['label']!r}  classes={el.get('classes','')}")

print()

# One edge to show width scaling
print("=== Edges ===")
for el in elems_per:
    d = el["data"]
    if "source" in d:
        print(f"  {d['id']:30s}  source={d['source']}  target={d['target']}  width={d['width']}  classes={el.get('classes','')}")