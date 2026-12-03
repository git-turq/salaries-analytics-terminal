# Phase A: setup (Senior alone, about 20 minutes)

**Needs:** the v0.0.2 app as it is now: `uv run app.py` works and `uv run pytest -q` passes.
**Produces:** trimmed dependencies, the design kit copied into the app, the Tailwind build pointed at `assets/`, and a baseline.

No juniors in this phase.

## Steps

1. **Baseline.** Run `uv run pytest -q` and record the result in `docs/BUILD_LOG.md` under a new heading `## v0.0.3`. If the baseline fails, that's pre-existing: note it and continue. Phase B rewrites the failing parts anyway if they're in `test_elements.py`.
2. **Dependencies.**
   ```powershell
   uv remove dash-cytoscape dash-mantine-components
   uv sync
   ```
   Don't touch any other pin. Leave the imports in the old files alone; Phase C deletes those files. Expect `uv run app.py` to break until Phase C. That's fine.
3. **Copy the design kit** (source: `docs/design/mockups_R3/`):

   | From | To |
   |---|---|
   | `docs/design/mockups_R3/logos/*.png` (30 files) | `assets/logos/` |
   | `docs/design/mockups_R3/logos/conf/*.png` (32 files) | `assets/logos/conf/` |
   | `docs/design/mockups_R3/team_colors.json` | `salaries_terminal/branding/team_colors.json` |
   | `docs/design/mockups_R3/conference_colors.json` | `salaries_terminal/branding/conference_colors.json` |

   Copy with PowerShell `Copy-Item` (not a Python script). Then count the files: 30 team logos, 32 conference logos.
4. **Tailwind build target.** In `package.json`, set `"build:css": "tailwindcss -i ./src/input.css -o ./assets/tailwind.css --minify"`. Then delete the `dist/` folder: it was a test build that nothing loads.
5. **Check that Node runs through uv:** `uv run node --version` (expect v24.x) and `uv run npm run build:css`.
   - `src/input.css` is still just `@import "tailwindcss";`, so this only proves the pipeline. `assets/tailwind.css` should appear.
   - If `npm` isn't found, run `uv sync --group dev` and try again.
6. **Tailwind doctor:** `uv run python .kilo/skills/build-tailwind-css-reliably/scripts/tailwindkit.py doctor --project .` Record the version it reports (expect 4.3.x).

## Gate A (write each result in BUILD_LOG)
- [ ] `uv.lock` / `pyproject.toml` no longer list `dash-cytoscape` or `dash-mantine-components`; `dash==4.5.1` is still pinned.
- [ ] 30 files in `assets/logos/`, 32 in `assets/logos/conf/`, and both JSON files in `salaries_terminal/branding/`.
- [ ] `uv run npm run build:css` exits 0 and `assets/tailwind.css` exists.
- [ ] `dist/` is gone.

Gate passed → go straight to Phase B.
