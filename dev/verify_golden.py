"""Verify golden numbers against SPEC section 14."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
from salaries_terminal.data import load_tables
from salaries_terminal.flows import compute_flow_view

tables = load_tables()

views = [
    ("FA ON, For team", compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")),
    ("FA OFF, For team", compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For team")),
    ("FA ON, For next", compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For next team")),
    ("FA OFF, For next", compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For next team")),
]

for name, v in views:
    json.dumps(v)
    print(f"{name}: JSON OK")

v = views[0][1]
checks = [
    ("Team per_1m", v["team"]["per_1m"], 42.061),
    ("In Draft per_1m", v["inflow"][0]["per_1m"], 36.968),
    ("In NBA per_1m", v["inflow"][1]["per_1m"], 33.497),
    ("In FA per_1m", v["inflow"][2]["per_1m"], 138.090),
    ("In Else per_1m", v["inflow"][3]["per_1m"], None),
    ("In Draft pct", v["inflow"][0]["pct"], 42.804),
    ("In NBA pct", v["inflow"][1]["pct"], 35.619),
    ("In FA pct", v["inflow"][2]["pct"], 21.577),
    ("excluded_no_salary", v["team"]["excluded_no_salary"], 4),
]
for c in v["inflow"][1]["children"]:
    if "San Antonio" in c["label"]:
        checks.append(("In NBA child SAS per_1m", c["per_1m"], 48.342))
        checks.append(("In NBA child SAS pct", c["pct"], 12.925))
    if c["label"].startswith("Other"):
        checks.append(("In NBA child Other per_1m", c["per_1m"], 17.533))
        checks.append(("In NBA child Other pct", c["pct"], 1.020))
for c in v["inflow"][0]["children"]:
    if c["label"] == "ACC":
        checks.append(("In Draft child ACC per_1m", c["per_1m"], 26.782))
        checks.append(("In Draft child ACC pct", c["pct"], 28.152))
    if c["label"] == "SEC":
        checks.append(("In Draft child SEC per_1m", c["per_1m"], 619.385))
        checks.append(("In Draft child SEC pct", c["pct"], 0.158))
checks.append(("Out NBA per_1m", v["outflow"][1]["per_1m"], 25.380))
checks.append(("Out NBA pct", v["outflow"][1]["pct"], 31.129))
checks.append(("Out FA per_1m", v["outflow"][0]["per_1m"], 70.079))
checks.append(("Out FA pct", v["outflow"][0]["pct"], 10.915))
checks.append(("Out Else per_1m", v["outflow"][2]["per_1m"], 44.134))
checks.append(("Out Else pct", v["outflow"][2]["pct"], 0.219))

v2 = views[1][1]
checks.append(("FA OFF In NBA per_1m", v2["inflow"][1]["per_1m"], 43.551))
checks.append(("FA OFF In NBA pct", v2["inflow"][1]["pct"], 50.590))
checks.append(("FA OFF In Else per_1m", v2["inflow"][2]["per_1m"], 113.911))
checks.append(("FA OFF In Else pct", v2["inflow"][2]["pct"], 6.606))
checks.append(("FA OFF Out NBA per_1m", v2["outflow"][0]["per_1m"], 30.417))
checks.append(("FA OFF Out NBA pct", v2["outflow"][0]["pct"], 42.044))

v3 = views[2][1]
checks.append(("For next FA ON Out NBA per_1m", v3["outflow"][1]["per_1m"], 28.738))
checks.append(("For next FA ON Out FA per_1m", v3["outflow"][0]["per_1m"], 67.752))
checks.append(("For next FA ON Out Else per_1m", v3["outflow"][2]["per_1m"], None))

v4 = views[3][1]
checks.append(("For next FA OFF Out NBA per_1m", v4["outflow"][0]["per_1m"], 39.019))

all_ok = True
for label, actual, expected in checks:
    if expected is None:
        ok = actual is None
        print(f"  {'OK' if ok else 'FAIL'} {label}: {actual}  (expected {expected})")
    else:
        ok = abs(actual - expected) < 0.01 if actual is not None else False
        print(f"  {'OK' if ok else 'FAIL'} {label}: {actual:.3f}  (expected {expected})")
    if not ok:
        all_ok = False

# Pct totals
for label, v in [(views[0][0], views[0][1]), (views[1][0], views[1][1])]:
    pcts = [g["pct"] for g in v["inflow"] if g["pct"] is not None]
    total = sum(pcts)
    ok = abs(total - 100) < 0.05
    print(f"  {'OK' if ok else 'FAIL'} {label} inflow pct sum: {total:.3f}  (expected ~100)")
    if not ok:
        all_ok = False

print(f"\n{'ALL CHECKS PASSED' if all_ok else 'SOME CHECKS FAILED'}")