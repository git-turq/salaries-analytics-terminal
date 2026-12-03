# Phase C: the new page (3 builders in parallel, then you integrate, then 1 tester)

**Needs:** Gate B passed.
**Produces:** the redesigned app running at http://127.0.0.1:8050 and looking like mockup R3.

This is the big phase. The three builders work on separate files. **They agree only through the SPEC's names**:
- element ids (§6, §7);
- CSS class names (§8.2, §9.2);
- the clientside function name `sat.render_map` (§8.1).

Don't let them invent new ones.

## Senior: before the juniors
1. Open `docs/design/mockups_R3/index.html` in a browser and click through it: groups, "+4 more", "Show fewer", the magnifier, Back, Guide, the under panel, Names → Nickname, and switching teams.
2. Tell each junior to open it too.

## Junior C1: styles (builder)
> **Junior brief C1**
> You own: `src/input.css`, `assets/icons/guide.svg` (new), `assets/icons/panel-under.svg` (new).
> 1. Write `src/input.css` to SPEC_v0.0.3 §9.2: the `@import`, the two `@source` lines, `@theme`, `:root`, then `@layer components`.
>    - Inside `@layer components`, port **every** class from the `<style type="text/tailwindcss">` block of `docs/design/mockups_R3/index.html`. The mockup is Tailwind v3 syntax, so convert to v4:
>      - colors come from the `@theme` tokens (`text-ink-3`, `border-line-2`, `bg-bar`, …);
>      - keep every `color-mix(...)` value exactly.
>    - Leave the mockup's `.seg`, `.seg button` and `.switch` rules **out**. Instead, after the layer, add the "Dash 4 overrides" block from §9.2 exactly as written, **outside** any `@layer`.
> 2. Build with `uv run npm run build:css`.
>    - It must exit 0.
>    - If `@apply` rejects a class, check it: `uv run python .kilo/skills/build-tailwind-css-reliably/scripts/tailwindkit.py check-class '<class>' --project .`. Then fix it, or write plain CSS with the same values.
> 3. The two SVG icons, per §9.3: 16×16 viewBox, `fill="none"`, `stroke="#4B515A"`, `stroke-width="1.4"`. Copy the path/rect data from the mockup's Guide and under-panel buttons.
> 4. Report the build output's last line, and any class you had to rewrite as plain CSS.

## Junior C2: the map script (builder)
> **Junior brief C2**
> You own: `assets/flowmap.js` (new).
> 1. Port the second `<script>` block of `docs/design/mockups_R3/index.html` into `assets/flowmap.js`, following SPEC_v0.0.3 §8.1 (contract and replacements), §8.2 (what to show) and §8.3 (interactions).
>    - Keep the mockup's constants, sizes and algorithms.
>    - Remove the controls wiring and `guide()`.
>    - Create the Back button inside `#flow-map`.
> 2. Keep **state between calls** on one module-level object: `{viewSig, open, more, focus}`, where `viewSig = team_id|start|end|separate_fa|outflow_basis`.
>    - When a call arrives with a different `viewSig`, reset to the defaults (§8.3).
>    - When only `names` changed, keep the state.
> 3. Start the animation loop and the mousemove/resize listeners **once** (guard with `window.__satBound`). Everything must survive `#flow-map` being empty or 0 px wide on the first call: wrap `render` and `frame` in try/catch so the page never breaks.
> 4. Every class name you put into the DOM must be a whole, literal string that appears in §8.2 or §9.2 (Tailwind reads the source text).
> 5. Merged "+k more" % = (sum of hidden children's production ÷ `view.team.production`) × 100 (§8.2).
> 6. Check: `uv run node --check assets/flowmap.js` (no output means OK).
>    You can test the drawing without Dash by temporarily pointing a copy of the mockup HTML at your file. Don't commit that copy.
> Report what you changed from the mockup script, and why.

## Junior C3: page, callbacks, Guide (builder)
> **Junior brief C3**
> You own:
> - `salaries_terminal/layout.py` (rewrite)
> - `salaries_terminal/callbacks.py` (rewrite)
> - `salaries_terminal/guide.py` (new)
> - `salaries_terminal/config.py` (edit)
> - `app.py` (edit)
> - `tests/test_layout.py` (new)
>
> 1. `layout.py` to SPEC_v0.0.3 §6, every id and class string exactly as written. Use only `dash.html` and `dash.dcc`; no `dmc`, no `cyto`.
> 2. `callbacks.py` to §7: the four callbacks. Register the clientside one with
>    `app.clientside_callback(ClientsideFunction(namespace="sat", function_name="render_map"), Output("flow-map-status", "children"), Input("flow-view", "data"), Input("names", "value"), State("branding", "data"))`.
>    Use `cached_flow_view` from `salaries_terminal/cache.py`.
> 3. `guide.py` to §7.1. Match the mockup's Guide wording and the fixed Tatum example exactly.
> 4. `config.py`: remove `COLORS`, `MODE_PER`, `MODE_PCT`; add `GOOGLE_FONTS_URL` (§9.4). `app.py`: `Dash(__name__, title=APP_TITLE, external_stylesheets=[GOOGLE_FONTS_URL])`. Keep the `_set_react_version` line. Warm the default view once (§4.3).
> 5. `tests/test_layout.py`: the two tests in §11 (layout ids; no old libraries).
> 6. Before using any Dash prop not in the SPEC, look it up with dashkit.
>    Run `uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py` once Senior has deleted the old files (integration step 1). Until then the imports of `elements.py` may fail, so don't import them.

## Senior: integration
1. Delete the replaced files (SPEC §2):
   - `salaries_terminal/elements.py`, `salaries_terminal/styles.py`;
   - `assets/float.js`, `assets/hover.js`, `assets/style.css`;
   - `tests/test_elements.py`.

   Some scripts in `dev/` (for example `check_phase2.py`, `check_phase3.py`, `print_elements.py`) import the deleted modules. They're v0.0.1 history: leave them in place, don't run them, and note this in BUILD_LOG.
2. `uv run npm run build:css`, **after** all three builders are done. Classes in C2's and C3's files only exist once they've been scanned.
3. `uv run pytest -q`, then `uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py`.
4. Start the app with `uv run app.py` and open http://127.0.0.1:8050. Compare it side by side with the mockup.
   - **Map doesn't draw:** open the browser console.
     - Check that `window.dash_clientside.sat.render_map` exists.
     - Check that `#flow-map` has a non-zero size.
     - Check that `flow-view` actually has data (Dash dev tools: the callback graph).
   - **Controls look like default Dash:** the §9.2 override block isn't winning. Check that it's outside `@layer`, and that `assets/tailwind.css` was rebuilt.
   - Allow two real attempts; if it still won't draw, that's stop condition 4.
5. Fix small things yourself. Send larger ones back to the owning junior with a precise note.

## Tester C (after integration)
> **Tester brief C**
> Don't edit any file. Run, and paste the last lines of each:
> 1. `uv run pytest -q`: all pass (`test_elements.py` no longer exists).
> 2. `uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py check-app app.py`: no errors.
> 3. `uv run node --check assets/flowmap.js`: exit 0.
> 4. `uv run npm run build:css`, then `uv run python .kilo/skills/build-tailwind-css-reliably/scripts/tailwindkit.py audit --project .`: list any reported missing classes. Custom component names (`node`, `tile`, `hub`, `seg`…) being "unknown utilities" is expected.
> 5. Only if Playwright and Chromium are already installed: `uv run python .kilo/skills/build-dash-apps-reliably/scripts/browser_smoke.py app.py --expect-text "production flow"`. If they're not installed, write "skipped: Playwright not installed". **Don't install it.**
> 6. `uv run python -c "import app; print('ok')"` and confirm that no file under `salaries_terminal/` imports `dash_cytoscape` or `dash_mantine_components`.

## Gate C
- [ ] Tester items 1–4 (and 6) pass; 5 passes or is skipped.
- [ ] The page opens; the default view shows SPEC §10's on-screen numbers.
- [ ] No red errors in the browser console on load.

Gate passed → go straight to Phase D.
