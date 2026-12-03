"""Senior spot-check: reader rules and golden numbers in notebooks."""

import json

CHECKS = {
    "notebooks/01_database_tour.ipynb": ["VLOOKUP", "stay", "Jrue"],
    "notebooks/02_game_score_and_production.ipynb": ["27.3", "weighted", "619"],
    "notebooks/03_inflows_and_outflows.ipynb": ["36.968", "138.090", "Other (4)"],
    "notebooks/04_how_dash_draws_the_map.ipynb": ["Store", "callback", "float.js"],
}

for p, needles in CHECKS.items():
    with open(p, encoding="utf-8") as f:
        nb = json.load(f)
    src = "".join("".join(c["source"]) for c in nb["cells"])
    outs = ""
    for c in nb["cells"]:
        for o in c.get("outputs", []):
            t = o.get("text")
            if isinstance(t, list):
                outs += "".join(t)
            elif "text/plain" in o.get("data", {}):
                d = o["data"]["text/plain"]
                outs += "".join(d) if isinstance(d, list) else d
    blob = src + outs
    md = sum(1 for c in nb["cells"] if c["cell_type"] == "markdown")
    found = {n: (n in blob) for n in needles}
    print(f"{p}: {md} markdown / {len(nb['cells'])} cells | "
          f"needles: {found}")
