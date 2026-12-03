# GIT: commit the final version to `main`, then build the deploy folder

**To:** the GIT agent. **From:** the PM, for the Chief. **Date:** 2026-12-03 (due today).
You do git and file copying only. Don't change app code, except the two lines in the deploy copy of `app.py` (Part B, step 4).

**Never:**
- push (the Chief pushes);
- publish to Plotly Cloud (the Chief says when);
- force-anything, `reset --hard`, rebase, or delete branches.

## Before you start
- The Chief has **accepted the build as is**. The BUILDER's last full test run (Gate 2) never finished, so don't wait for a Gate 2 line in BUILD_LOG. Make sure no test or build process is still running (no `pytest` or `npm` process), then go ahead.
- Run `git status -sb`. Expect `## master...origin/master`, with the FIX changes modified, deleted or untracked.
- Run `git rev-parse --short HEAD` and `git rev-parse --short origin/main`, one at a time. Both should be `8f743ec`.

## Part A: commit everything to `main`
Your local branch is `master`, but it tracks GitHub's **old** `master` (`f0de3d9`). The current code is on GitHub's `main`. Since `HEAD` equals `origin/main`, you can switch to a local `main` and your uncommitted changes come along.

1. **Switch to `main`.**
   - If `git branch --list main` prints nothing: `git switch -c main --track origin/main`.
   - Otherwise: `git switch main`. If git refuses (local `main` points somewhere else), **stop and report**.
   - Then `git status -sb` must show `## main...origin/main` with the same changes as before.
2. **Leave out scratch files.** Don't commit `dev/_probe.py` (the builder's scratch script), or any other file named `_probe*` / `scratch*`. Leave them untracked and list them in your report.
3. **Stage:**
   ```
   git add -A -- . ":!dev/_probe.py"
   git status --short
   ```
   Check the staged list.
   - **Expected:** README.md, assets/flowmap.js, assets/season-comparison.css (deleted), assets/tailwind.css, docs/BUILD_LOG.md, salaries_terminal/callbacks.py, salaries_terminal/comparison.py (deleted), salaries_terminal/guide.py, salaries_terminal/layout.py, src/input.css, tests/test_layout.py, tests/test_stress.py, and the files in instructions/v0.0.4b/. Possibly small bug fixes the builder logged.
   - **Stop and report**, without committing, if `db/`, `node_modules/`, `.venv/`, `__pycache__/`, `.kilo/`, `deploy/` or any `.duckdb` file is staged.
4. **Commit:**
   ```
   git commit -m "v0.0.4b-c: remove Compare seasons, restore original layout, hide Top 3 in per-$1M mode, stress tests"
   ```
5. **Report:**
   - `git log --oneline -3`;
   - `git status -sb`. It should say `## main...origin/main [ahead 1]`, which means it's ready for the Chief to push with a plain `git push`.

## Part B: build the deploy folder
This folder is what gets uploaded to Plotly Cloud: **only what the app needs to run.** It lives at `deploy/` in the project, but git ignores it locally, so it never gets committed.

1. **Make git ignore it locally:** append the line `deploy/` to `.git/info/exclude`. That file is local-only, so there's nothing to commit.
2. **Start clean.** If `deploy/` already exists, list its contents and **stop and ask** before removing it. Then create the empty folder.
3. **Copy these, and nothing else:**

   | From | To |
   |---|---|
   | `app.py` | `deploy/app.py` |
   | `salaries_terminal/` (**without** `__pycache__/`) | `deploy/salaries_terminal/` |
   | `assets/` (all of it: tailwind.css, flowmap.js, favicon, icons, logos, sptlogo) | `deploy/assets/` |
   | `db/nba.duckdb` (**not** `db/backup/`) | `deploy/db/nba.duckdb` |

   **Not copied:** `db/backup/`, `src/`, `node_modules/`, `package*.json`, `tests/`, `dev/`, `notebooks/`, `docs/`, `instructions/`, `data_fix/`, `logoimages/`, `localskills/`, `main.py`, `pyproject.toml`, `uv.lock`, `README.md`.

4. **Two edits in the copy `deploy/app.py` only** (never the original):
   - **Debug off:** change `debug=True` to `debug=False`.
   - **Server line:** add `server = app.server` on its own line, right after `register_callbacks(app)`. Hosts that use gunicorn look for this.
5. **Write the requirements** from the project folder:
   ```
   uv export --no-dev --no-hashes --no-emit-project --format requirements-txt -o deploy/requirements.txt
   ```
   Check the file lists `dash==4.5.1`, `duckdb`, `pandas` and `plotly`, and **no** `pytest`, `ipykernel` or `nodejs-wheel-binaries`.
6. **Add `deploy/.gitignore`** with two lines, `__pycache__/` and `*.pyc`. Plotly's uploader skips whatever this file lists.
7. **Test the folder on its own, from inside `deploy/`.** It must not touch the main project's environment:
   ```
   cd deploy
   uv run --no-project --python 3.13 --with-requirements requirements.txt python -c "from app import app; from salaries_terminal.config import DB_PATH; print(DB_PATH); c = app.server.test_client(); print(c.get('/').status_code, c.get('/_dash-layout').status_code)"
   ```
   - It must print a `DB_PATH` **inside `deploy/db/`**, then `200 200`.
   - **Repeat with `--python 3.12`.** Report whether that works too, so the Chief knows which Python versions are safe to pick in Plotly's menu.
   - Afterward, delete any `__pycache__/` folders the test created inside `deploy/`.
8. **Report** (no publishing):
   - the full file list (`find deploy -type f | sort`, or summarize the 30 team logos and the league logos as counts);
   - the total size (`du -sh deploy`). It must be **under 80 MiB**, Plotly's web-upload limit. Expect about 30 MB.
   - the test results for 3.13 and 3.12;
   - the two lines you changed in `deploy/app.py`.

## Final report (one message, under 20 lines)
```
## GIT commit + deploy report
**Commit:** <hash> on main, ahead 1 of origin/main (not pushed)
**Left untracked:** <scratch files>
**Deploy folder:** <size>, <file count>; test 3.13: ✅/❌  3.12: ✅/❌
**Ready for the Chief:** review → `git push` → upload deploy/ to Plotly Cloud (main file: app.py)
```
