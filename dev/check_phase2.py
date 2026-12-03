import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import dash

from salaries_terminal.callbacks import register_callbacks


class FakeApp:
    def __init__(self):
        self.store = {}

    def callback(self, *o, **k):
        def deco(f):
            self.store[f.__name__] = f
            return f
        return deco


fa = FakeApp()
register_callbacks(fa)
uv = fa.store["update_view"]
rm = fa.store["render_map"]

view, note, e1, e2 = uv("BOS", "game_score", "2023-24", "2025-26", True, "For team")
print("note:", repr(note), "| errors:", e1, e2)
t = view["team"]
print("team per_1m:", round(t["per_1m"], 3), "excluded:", t["excluded_no_salary"])
print("in:", [(g["label"], round(g["per_1m"], 3) if g["per_1m"] is not None else None) for g in view["inflow"]])
print("out:", [(g["label"], round(g["per_1m"], 3) if g["per_1m"] is not None else None) for g in view["outflow"]])

v2, n2, se, ee = uv("BOS", "game_score", "2025-26", "2023-24", True, "For team")
print("invalid window: store is no_update:", v2 is dash.no_update, "| note is no_update:", n2 is dash.no_update)
print("  errors:", repr(se), repr(ee))

els, _lay, _back = rm(view, "% of team", {"expanded": None, "focus": None})
team = [e for e in els if e["data"]["id"] == "team"][0]
draft = [e for e in els if e["data"]["id"] == "in:Draft"][0]
print("pct-mode team label:", repr(team["data"]["label"]))
print("pct-mode Draft label:", repr(draft["data"]["label"]))
els2, lay2, back2 = rm(view, "Per $1M", {"expanded": None, "focus": None})
print("base map: n elements:", len(els2), "| fresh layout:", lay2, "| back hidden:", back2)
print("None view ->", rm(None, "Per $1M", None))
