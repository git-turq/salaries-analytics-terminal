# Phase 0: Setup (Senior alone, about 20 minutes)

**Needs:** nothing. **Produces:** dependencies installed, folders created, a sanity check that the data reads correctly, `docs/BUILD_LOG.md`.
**No junior agents in this phase.** It is small, and everything later depends on it being right.

## Steps

1. **Read** everything listed in `00_START_HERE.md` → "Read these first".

2. **Check the environment** (from `CapstoneProjPt2/`):
   ```
   uv sync
   uv run python .kilo/skills/build-dash-apps-reliably/scripts/dashkit.py doctor
   ```
   `doctor` should report Dash 4.5.1, dash-cytoscape 1.0.2, DMC 3.0.0, Plotly 7.1.0. If it doesn't, **stop and report**. Don't change pins.

3. **Add dependencies:**
   ```
   uv add duckdb pandas
   uv add --dev pytest ipykernel nbconvert
   ```
   Write the resolved versions of duckdb and pandas into BUILD_LOG. (On 2026-11-21 the PM saw duckdb 2.0.1 and pandas 3.1.1. Either is fine.)

4. **Create the folders and empty files** from SPEC §3:
   - `salaries_terminal/__init__.py` (empty);
   - `assets/`, `notebooks/`, `tests/`, `dev/`.

   Write `salaries_terminal/config.py` fully, from SPEC §4 (it is just constants). Add the color table from SPEC §11 as a dict `COLORS` in `config.py`.

5. **`.gitignore`:** add `.ipynb_checkpoints/` and `.pytest_cache/`. Leave everything else alone.

6. **Data sanity check.** Write `dev/sanity_check.py`, which opens the DB **read-only** and prints:
   - the row count of `player_teamseason` where `season_type='regular'` (expect **12,592**);
   - the BOS regular-season rows in 2023-24..2025-26 (expect **58**, of which **54** have salary);
   - the Python type of one `avg_pts` value as loaded by `.df()`. The PM saw `numpy.float64` with duckdb 2.0.1. Older versions give `decimal.Decimal`, which is why SPEC §2 rule 9 says to cast to float either way.

   Run it:
   ```
   PYTHONIOENCODING=utf-8 uv run python dev/sanity_check.py
   ```
   (In PowerShell: `$env:PYTHONIOENCODING='utf-8'; uv run python dev/sanity_check.py`.)
   If the counts differ, **stop and report**: the DB may have been rebuilt, and the golden numbers in SPEC §14 would be stale.

7. **Create `docs/BUILD_LOG.md`** with a header and a "Phase 0" section: what you did, versions, the sanity numbers.

8. **Commit:** `git add -A && git commit -m "v0.0.1 phase 0: setup"`. If git refuses, follow the Git rule in `00_START_HERE.md` (skip, log, report; never configure identity).

9. **Report** to the Chief using the template.

## Done when

- `doctor` passes;
- duckdb and pandas are in `pyproject.toml`;
- the sanity counts match;
- `config.py` exists;
- BUILD_LOG exists.
