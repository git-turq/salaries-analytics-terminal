"""Senior verification of Phase 3 behaviors (a-l, Python-side)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import dash

from salaries_terminal.callbacks import _next_ui_state, register_callbacks
from salaries_terminal.data import load_tables
from salaries_terminal.elements import build_elements
from salaries_terminal.flows import compute_flow_view

tables = load_tables()
view = compute_flow_view(tables, "BOS", "2023-24", "2025-26", True, "For team")
base = build_elements(view, "Per $1M", {"expanded": None, "focus": None})
ok = []


def check(label, cond, evidence=""):
    ok.append((label, cond, evidence))


# a: expand in:NBA -> 7 children + 1 magnifier on the left
els = build_elements(view, "Per $1M", {"expanded": "in:NBA", "focus": None})
children = [e for e in els if e.get("data", {}).get("kind") == "child"]
mags = [e for e in els if e.get("data", {}).get("kind") == "magnifier"]
spurs = [e for e in children if e["data"]["id"] == "in:NBA:San Antonio Spurs"]
check("a expand in:NBA", len(children) == 7 and len(mags) == 1
      and all(e["position"]["x"] == -640 for e in children)
      and spurs and spurs[0]["data"]["label"].startswith("San Antonio Spurs\n48.3 per $1M")
      and mags[0]["position"]["x"] == -425,
      f"{len(children)} children, magnifier at {mags[0]['position'] if mags else None}")

# b: collapse
s = _next_ui_state("flow-map", "group", "in:NBA", {"expanded": "in:NBA", "focus": None})
check("b collapse", s == {"expanded": None, "focus": None}, str(s))

# c: draft children, ACC on top
els_c = build_elements(view, "Per $1M", {"expanded": "in:Draft", "focus": None})
draft_children = [e for e in els_c if e.get("data", {}).get("kind") == "child"]
acc = [e for e in draft_children if e["data"]["id"] == "in:Draft:ACC"]
sec = [e for e in draft_children if e["data"]["id"] == "in:Draft:SEC"]
check("c draft children", acc and acc[0]["data"]["label"].startswith("ACC\n26.8 per $1M")
      and sec and sec[0]["data"]["label"].startswith("SEC\n619.4 per $1M"),
      f"{len(draft_children)} children")

# d: outflow FA children on the right
els_d = build_elements(view, "Per $1M", {"expanded": "out:Free Agency", "focus": None})
fa_children = [e for e in els_d if e.get("data", {}).get("kind") == "child"]
check("d outflow children right", fa_children and all(e["position"]["x"] == 640 for e in fa_children),
      f"{len(fa_children)} children at x=640")

# e: one at a time
s = _next_ui_state("flow-map", "group", "out:NBA", {"expanded": "in:Draft", "focus": None})
check("e switch groups", s == {"expanded": "out:NBA", "focus": None}, str(s))

# f: focus mode
s = _next_ui_state("flow-map", "magnifier", "mag:in:NBA", {"expanded": "in:NBA", "focus": None})
els_f = build_elements(view, "Per $1M", s)
kinds = [e.get("data", {}).get("kind") for e in els_f]
ghost = [e for e in els_f if e.get("data", {}).get("kind") == "ghost"]
check("f focus mode", s == {"expanded": "in:NBA", "focus": "in:NBA"}
      and "team" not in kinds and len(ghost) == 1
      and ghost[0]["data"]["label"] == "\u2192 Boston Celtics"
      and kinds.count("group") == 1 and kinds.count("child") == 7,
      f"kinds={set(kinds)}, ghost={ghost[0]['data']['label'] if ghost else None}")

# g: back button
s = _next_ui_state("back-button", None, None, {"expanded": "in:NBA", "focus": "in:NBA"})
check("g back keeps expanded", s == {"expanded": "in:NBA", "focus": None}, str(s))

# h: ghost click
s = _next_ui_state("flow-map", "ghost", "ghost", {"expanded": "in:NBA", "focus": "in:NBA"})
check("h ghost exits focus", s == {"expanded": "in:NBA", "focus": None}, str(s))

# i: FA off, Direct/Agents line
view_off = compute_flow_view(tables, "BOS", "2023-24", "2025-26", False, "For team")
els_i = build_elements(view_off, "Per $1M", {"expanded": "in:NBA", "focus": None})
spurs_i = [e for e in els_i if e["data"].get("id") == "in:NBA:San Antonio Spurs"]
check("i direct/agents label", spurs_i and "Direct" in spurs_i[0]["data"]["label"] and "Agents" in spurs_i[0]["data"]["label"],
      repr(spurs_i[0]["data"]["label"]) if spurs_i else "missing")

# j: team change collapses
s = _next_ui_state("team-select", None, None, {"expanded": "in:NBA", "focus": "in:NBA"})
check("j control resets", s == {"expanded": None, "focus": None}, str(s))

# k precondition: every node (not edge) has hx/hy (float.js needs them)
missing = [e["data"]["id"] for e in base + els + els_f
           if "position" in e and e.get("data", {}).get("hx") is None]
check("k hx/hy present", not missing, f"missing={missing}")

# l: no_update for team/child taps
s1 = _next_ui_state("flow-map", "team", "team", {"expanded": None, "focus": None})
s2 = _next_ui_state("flow-map", "child", "in:NBA:ACC", {"expanded": "in:Draft", "focus": None})
check("l team/child taps no_update", s1 is dash.no_update and s2 is dash.no_update, "both no_update")

for label, cond, ev in ok:
    print(("PASS " if cond else "FAIL ") + label + (" | " + ev if ev else ""))
print("ALL PASS" if all(c for _, c, _ in ok) else "SOME FAILED")

