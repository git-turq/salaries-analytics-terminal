# Phase 3: Expand, Direct/Agents, focus mode, float on the real map (1 builder + 1 tester)

**Needs:** Phase 2 done (the live base map works).
**Produces:** clicking works the way the Chief drew it:
- a group expands into its children, and collapses again;
- free-agency-off children show Direct/Agents;
- the magnifier opens focus mode, with the ghost stub and a Back button;
- the nodes drift on the real map.

This phase is **one builder**. `elements.py` and `callbacks.py` change together and must stay consistent, so splitting them would cost more than it saves.

```
 Senior: prep ── Junior F: interactions ── Junior T3: tests + click-through ── Senior: integrate, commit, report
```

---

## Junior brief F: interactions

> **You own:** `salaries_terminal/elements.py`, `salaries_terminal/callbacks.py`. **Read but don't edit** `assets/float.js`. It is already done; you only confirm it works here.
> **Read first:**
> - SPEC §10, "Expand / collapse" and "Focus mode";
> - SPEC §12, callback 2;
> - SPEC §10, the Direct/Agents label row;
> - `docs/reference/handwritten_notes_transcription.md`, pages 2–3 (the Chief's drawing of exactly this).
>
> **1. `elements.py`:** finish the `# Phase 3:` parts.
> - **Expanded group:** add its children at x = −640 (inflow) or +640 (outflow), stacked 90 apart and centered on 0. Add child→group (inflow) or group→child (outflow) edges, with widths scaled within the children tier.
> - Children are `kind: "child"` with the parent's color class, ids = FlowView keys, and labels per SPEC §10. NBA children get a third Direct/Agents line when the view's `params.separate_fa` is False.
> - Add the magnifier node `mag:<group key>`, label `"🔍"`, at the SPEC §10 position, `kind: "magnifier"`. No edge.
> - **Focus:** return **only** the focused group, its children, their edges, and the ghost node + group↔ghost edge (SPEC §10). No team node, no other groups, no magnifier.
> - A group with **no children** (an empty group) can still be expanded. It simply shows no children. Don't crash.
>
> **2. `callbacks.py`:** replace the minimal body of callback 2 with the full SPEC §12 logic. Read `ctx.triggered_id`.
> - If it's `"flow-map"`, read `tapNode["data"]["kind"]` and `["id"]`.
> - Map the magnifier id back to its group key by stripping the `"mag:"` prefix.
>
> **3. Expected behavior to verify in the browser** (`uv run app.py`):
>
> | # | Action | Expected |
> |---|---|---|
> | a | Click inflow **NBA** | 7 children appear on the far left: 6 teams + "Other (4)". San Antonio Spurs on top, 48.3 per $1M. A 🔍 appears by NBA. The camera zooms out to fit. |
> | b | Click **NBA** again | Children and 🔍 disappear. |
> | c | Click inflow **Draft** | Conference children: ACC on top, 26.8 per $1M; SEC shows 619.4. |
> | d | Click outflow **Free Agency** | Its children appear on the far **right**. |
> | e | With Draft expanded, click outflow **NBA** | Draft collapses and outflow NBA expands (one at a time). |
> | f | Expand inflow NBA, click 🔍 | Only NBA, its children and a ghost "→ Boston Celtics" on the right. The view zooms in. "← Back to full map" shows. |
> | g | Click **Back** | Full map, NBA still expanded. Back button hidden. |
> | h | Repeat f, then click the **ghost** | Same as g. |
> | i | Uncheck **Separate free agency**, expand inflow NBA | Children show three lines, including "Direct … · Agents …". |
> | j | Change the team while something is expanded | Everything collapses and the new team's map shows. |
> | k | Watch for 10 seconds | Nodes drift gently in every state (base, expanded, focus). Clicks still work. |
> | l | Open the browser console | No errors. |
>
> Report each with ✓/✗. If **k** fails (no drift on the real map), check that `flow-map` is the Cytoscape id and that every node has `hx`/`hy`, then report. Don't rewrite `float.js` beyond small fixes.

---

## Junior brief T3: tests (after F reports done)

> **You own:** `tests/test_elements.py` (add to it). Never edit app code.
> Add the two remaining SPEC §14 structure tests:
> - **expand:** `ui_state={"expanded": "in:NBA", "focus": None}` adds 7 child nodes and 1 magnifier;
> - **focus:** `{"expanded": "in:NBA", "focus": "in:NBA"}` gives no `team` node, exactly 1 ghost, and only `in:NBA` plus its children otherwise.
>
> Run:
> ```
> uv run pytest -q
> uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py
> ```
> Then **independently** redo F's browser table a–l and report ✓/✗ for each, with a screenshot of **f** if you can take one.

---

## Senior: integrate and close

1. Do a–l yourself once.
2. `uv run pytest -q` passes; `check-app` passes.
3. BUILD_LOG, commit `v0.0.1 phase 3: interactions`, report.
   - In the report, ask the Chief to try a, f, i and k themselves, and to say whether the drift amount and the focus zoom feel right. That's the second visual checkpoint.

## Done when

- a–l all ✓;
- tests and `check-app` pass.
