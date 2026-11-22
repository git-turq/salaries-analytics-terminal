# Phase 2: The live map (2 parallel builders + 1 tester)

**Needs:** Phase 1 done. The golden tests pass and the placeholder page shows. If the Chief asked for look changes at the Phase 1 checkpoint, apply them to `styles.py` / `config.py` **first** and note them in BUILD_LOG.

**Produces:** the real app. Changing any control recomputes the numbers and redraws the **base map**: team, group nodes and edges, with correct labels and line widths. Expanding and focus come in Phase 3.

```
 Senior: prep ──┬── Junior D: elements.py (FlowView → map elements) ─────┬── Junior T2: structure tests + check-app ── Senior: integrate, commit, report
                └── Junior E: callbacks.py + layout/app wiring ───────────┘
```

The contract between D and E is one function, fixed by SPEC §10:
`build_elements(view: dict, mode: str, ui_state: dict) -> list[dict]`.
E can call it before D is finished. Until then, stub it in a scratch file (not committed).

## Senior: before the juniors

Start D and E together with their briefs plus the standing rules.

---

## Junior brief D: map elements

> **You own:** `salaries_terminal/elements.py`.
> **Read first:** SPEC §8 (FlowView), §10 (all of it), §11 (class names). Look at the `PLACEHOLDER_ELEMENTS` in `layout.py` to see the target look. Run `PYTHONIOENCODING=utf-8 uv run python dev/print_view.py` to see a real FlowView.
>
> **What to build:** `build_elements(view, mode, ui_state)`. It is a **pure function**: no Dash imports, no database. In this phase, implement the **base map only**:
> - the team node, the group nodes on both sides, and the group edges;
> - labels per SPEC §10 (both modes; the team label never shows %);
> - classes (`kind`, color class, `empty`, `negative`);
> - edge `width` scaled within the group tier;
> - `hx`/`hy` on every node.
>
> Accept `ui_state` but **ignore** `expanded`/`focus` for now. Phase 3 adds those. Leave a clearly marked `# Phase 3:` comment where they will go.
>
> Suggested helpers (they make Phase 3 easy):
> - `_stack(n, gap) -> list[float]` (SPEC §10's centering formula);
> - `_fmt_value(node, mode) -> str`;
> - `_node(id, label, kind, side, group, x, y, classes)`;
> - `_edge(source, target, width, classes)`;
> - `_widths(values) -> list[float]`.
>
> Formatting: `f"{v:,.1f} per $1M"`, `f"{v:,.1f}%"`, `"—"` for None.
>
> **Self-check:** create `dev/print_elements.py`, which prints the elements for the default view in both modes. For the default view in "Per $1M" mode the inflow labels should read:
> - `Draft\n37.0 per $1M`
> - `NBA\n33.5 per $1M`
> - `Free Agency\n138.1 per $1M`
> - `Else\n—`
>
> and the team label `Boston Celtics\n42.1 per $1M`. Report them.

---

## Junior brief E: callbacks and wiring

> **You own:** `salaries_terminal/callbacks.py`, plus **edits** to `salaries_terminal/layout.py` and `app.py` (you are the only one touching them in this phase).
> **Read first:** SPEC §9 (control table, invalid window), §12 (the three callbacks). Then the skill's `references/contracts.md` → "Dash callback contract".
>
> **What to build:**
> 1. **`layout.py`:**
>    - build the team list and season list from `load_tables()` instead of hard-coded lists;
>    - **delete `PLACEHOLDER_ELEMENTS`** and start the Cytoscape with `elements=[]` (callback 3 fills it on load);
>    - make sure `back-button` starts hidden (`style={"display": "none"}`).
> 2. **`callbacks.py`:** `register_callbacks(app)` with:
>    - callback 1 `update_view`, fully as SPEC §12;
>    - callback 3 `render_map`, fully as SPEC §12;
>    - callback 2 `update_ui_state`, **minimal for now**: on a control change return `{"expanded": None, "focus": None}`; otherwise `dash.no_update`. Phase 3 fills in the click logic. Keep its Inputs exactly as SPEC §12 lists them, so Phase 3 only changes the body.
>
>    Use `from dash import Input, Output, State, ctx, no_update`. Call `load_tables()` inside the callback; it is cached, so that's cheap.
> 3. **`app.py`:** add `register_callbacks(app)`.
>
> **Watch out for:**
> - `excluded-note` text: `f"{n} player-seasons left out (no salary)"`, or `""` when n is 0.
> - `season-start.error` / `season-end.error`: `"Start must be on or before end"` or `None`. Look up `dmc.Select error` first.
> - `flow-map.layout` must be a **new dict every call**, or Cytoscape won't refit.
> - Never return numpy types into a Store. `compute_flow_view` already returns plain types; don't wrap it.
>
> **Check before reporting:**
> ```
> uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py
> uv run app.py
> ```
> In the browser:
> - the default view shows Celtics numbers;
> - switching the team to another team changes them;
> - Mode "% of team" switches the group labels to % while the team still shows per $1M;
> - unchecking "Separate free agency" removes the Free Agency nodes on both sides;
> - start 2025-26 / end 2023-24 shows the error on both selects and keeps the map;
> - "For next team" changes the outflow numbers;
> - the console has no errors.
>
> Report each with ✓/✗.

---

## Junior brief T2: structure tests (start after D and E report done)

> **You own:** `tests/test_elements.py` only. Never edit app code.
> Write these SPEC §14 structure tests now (the expand/focus tests come in Phase 3; leave a comment placeholder):
> - unique node ids;
> - every edge's source and target exist;
> - in "% of team" mode the team label contains "per $1M" and no "%".
>
> Build the view with `compute_flow_view(load_tables(), "BOS", "2023-24", "2025-26", True, "For team")`.
>
> Run:
> ```
> uv run pytest -q
> uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py
> ```
> Report the last lines of both.

---

## Senior: integrate and close

1. Run the app and do E's browser list yourself.
2. Compare the default view's numbers on screen to SPEC §14. Rounded to one decimal they must match.
3. `uv run pytest -q` passes; `check-app` passes.
4. BUILD_LOG, commit `v0.0.1 phase 2: live map and controls`, report.
   - The "How to see it" line should tell the Chief exactly what to click: switch team, toggle mode, uncheck free agency.

## Done when

- all controls drive the base map;
- the numbers match the golden table;
- the invalid window is handled;
- tests and `check-app` pass;
- the browser console is clean.
