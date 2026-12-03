"""POST real callback requests to the running app to verify the panel toggles."""

import json
import urllib.request

URL = "http://127.0.0.1:8050/_dash-update-component"
OUTPUT_KEY = "..side-panel.style...under-panel.style...panel-state.data.."
OUTPUTS = [
    {"id": "side-panel", "property": "style"},
    {"id": "under-panel", "property": "style"},
    {"id": "panel-state", "property": "data"},
]


def post(inputs, state, changed):
    body = {
        "output": OUTPUT_KEY,
        "outputs": OUTPUTS,
        "inputs": inputs,
        "state": state,
        "changedPropIds": changed,
    }
    req = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


BASE_STATE = [{"id": "panel-state", "property": "data", "value": {"side": False, "under": False}}]


def show(label, resp):
    r = resp["response"]
    side = r["side-panel"]["style"]
    under = r["under-panel"]["style"]
    st = r["panel-state"]["data"]
    print(f"{label}: side={json.dumps(side)} under={json.dumps(under)} state={st}")
    return side, under, st


# 1. side toggle clicked once -> side opens
s, u, st = show("side click 1", post(
    [{"id": "toggle-side", "property": "n_clicks", "value": 1},
     {"id": "toggle-under", "property": "n_clicks", "value": None}],
    BASE_STATE, ["toggle-side.n_clicks"]))
assert s.get("width") == "30%" and u == {"display": "none"} and st["side"] is True

# 2. side clicked again (n_clicks 2) -> closes
s, u, st = show("side click 2", post(
    [{"id": "toggle-side", "property": "n_clicks", "value": 2},
     {"id": "toggle-under", "property": "n_clicks", "value": None}],
    [{"id": "panel-state", "property": "data", "value": {"side": True, "under": False}}],
    ["toggle-side.n_clicks"]))
assert s == {"display": "none"} and st["side"] is False

# 3. under clicked once -> opens, side stays hidden
s, u, st = show("under click 1", post(
    [{"id": "toggle-side", "property": "n_clicks", "value": None},
     {"id": "toggle-under", "property": "n_clicks", "value": 1}],
    BASE_STATE, ["toggle-under.n_clicks"]))
assert u.get("flex") == "3" and s == {"display": "none"} and st["under"] is True

print("PANEL CALLBACK OK (real server)")
