"""Senior review of Phase 4: check all notebooks executed cleanly."""

import json
import glob

for p in sorted(glob.glob("notebooks/*.ipynb")):
    with open(p, encoding="utf-8") as f:
        nb = json.load(f)
    code = [c for c in nb["cells"] if c["cell_type"] == "code"]
    errs = [o for c in code for o in c.get("outputs", [])
            if o.get("output_type") == "error"]
    never = [c for c in code
             if not c.get("outputs") and c.get("execution_count") is None]
    src = "".join("".join(c["source"]) for c in nb["cells"])
    gold = [s for s in ["42.061", "36.968", "138.090", "619"] if s in src]
    print(f"{p}: {len(nb['cells'])} cells, {len(code)} code, "
          f"{len(errs)} error outputs, {len(never)} never-executed")
    for e in errs[:3]:
        print("   ERROR:", e.get("ename"), e.get("evalue"))
