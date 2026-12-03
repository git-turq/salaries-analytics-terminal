"""Print the FlowView for self-check against SPEC section 14 golden numbers."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from salaries_terminal.data import load_tables
from salaries_terminal.flows import compute_flow_view

tables = load_tables()

view1 = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
print("=== separate_fa=True, outflow='For team' ===")
print(json.dumps(view1, indent=2))

view2 = compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For team")
print("\n=== separate_fa=False, outflow='For team' ===")
print(json.dumps(view2, indent=2))

view3 = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For next team")
print("\n=== separate_fa=True, outflow='For next team' ===")
print(json.dumps(view3, indent=2))

view4 = compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For next team")
print("\n=== separate_fa=False, outflow='For next team' ===")
print(json.dumps(view4, indent=2))