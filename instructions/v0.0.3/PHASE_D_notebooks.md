# Phase D: notebooks updated (1 writer, then your review)

**Needs:** Gate C passed. The notebooks import the real app code.
**Produces:** notebooks 03 and 04 updated for v0.0.3, executed with outputs saved. Notebooks 01 and 02 don't change: the database and the Game Score math are the same.

The reader and the writing rules are the same as in `instructions/PHASE_4_notebooks.md`, sections "The reader" and "How to build a notebook reliably". Edit the generator scripts `dev/make_notebook_03.py` and `dev/make_notebook_04.py`; never hand-edit `.ipynb` JSON.

## Junior D1 (writer)
> **Junior brief D1**
> You own: `dev/make_notebook_03.py`, `dev/make_notebook_04.py`, `notebooks/03_inflows_and_outflows.ipynb`, `notebooks/04_how_dash_draws_the_map.ipynb`.
> Read first: `instructions/PHASE_4_notebooks.md` (the reader + how to build), `instructions/v0.0.3/SPEC_v0.0.3.md` §3, §4 and §8.
>
> **Notebook 03 (small edit):** wherever it shows the "Other (k)" child built on the server, replace that with the v0.0.3 rule:
> - the server now sends **every** child, sorted;
> - the **browser** shows the top 6 and folds the rest into "+k more" (only when there are more than 7).
>
> Show it with real data: list the 10 `in:NBA` children for the default Celtics view. Then add them up by hand the way the browser does: the last 4 come to 248.3 pts, which is 1.0% of 24,340.
> Add one markdown sentence near the first per-$1M result: per $1M is still computed and kept in the data, but v0.0.3 doesn't show it on the map. The map shows production points and % of team. Keep the per-$1M explanations; they're still correct.
>
> **Notebook 04 (rewrite the "how Dash draws the map" part):** the map is no longer a Cytoscape graph built in Python. Explain, in this order, with short code cells and plain words:
> 1. The page is built from plain Dash pieces. Print a few ids from `app.layout`.
> 2. Controls → `update_view` → the FlowView stored in `dcc.Store("flow-view")`. Show `cached_flow_view(...)` returning it, and show the caching: time two calls.
> 3. What the browser receives: print the hub numbers, one group and one tile from the FlowView, plus the matching branding entry (team colors, logo URL).
> 4. **Why the drawing moved into the browser** (`assets/flowmap.js`): the float and the bands must update about 60 times a second, and clicks should be instant. Use a spreadsheet analogy: Python is the model sheet that calculates; the browser script is the chart that redraws itself.
>    Show the clientside callback registration (print `app.callback_map` keys, or the relevant lines from `callbacks.py`). **Don't** try to run JavaScript in the notebook.
> 5. Tailwind in one paragraph: the class names in the `.py` and `.js` files are scanned by `uv run npm run build:css` and turned into `assets/tailwind.css`, which Dash loads automatically.
> 6. Keep a short "how to change things" cheat sheet, updated:
>    - a team color → `salaries_terminal/branding/team_colors.json`;
>    - a group pastel → `src/input.css` `:root`, then rebuild the CSS;
>    - the Guide wording → `salaries_terminal/guide.py`;
>    - how many tiles show before "+k more" → `TOP_N_CHILDREN` in `config.py`.
>
> Remove every mention of Cytoscape, DMC, `elements.py`, "Per $1M mode" and "Mode".
> Execute both notebooks in place: `uv run jupyter nbconvert --to notebook --execute --inplace notebooks/0N_....ipynb`. Both must run with no errors.

## Senior review
Open both notebooks and read them as the Chief would. Spot-check that every number quoted in a markdown cell matches the output right above it.

## Gate D
- [ ] Both notebooks execute with no errors (show the nbconvert output lines).
- [ ] No mention of Cytoscape, DMC or `elements.py` remains: `Select-String -Path notebooks\*.ipynb -Pattern "cytoscape|mantine|elements.py"` returns nothing.

Gate passed → go straight to Phase E.
