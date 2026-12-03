# Phase B: backend (2 builders in parallel, then 1 tester)

**Needs:** Gate A passed.
**Produces:**
- full children lists;
- `params.top_n`;
- the cached view;
- the branding data;
- their tests.

## Senior: before the juniors
Read SPEC_v0.0.3 §4, §5, §10 and §11. Nothing else to prepare.

## Junior B1: flows + cache (builder)
> **Junior brief B1**
> You own: `salaries_terminal/flows.py`, `salaries_terminal/cache.py` (new), `tests/test_flows.py`, `tests/test_cache.py` (new).
> 1. In `flows.build_children`, delete the whole `if len(children) > TOP_N_CHILDREN:` block (the "Other (k)" merge). Keep the sort and the `_clean` loop exactly as they are. Children now include every source. See SPEC_v0.0.3 §4.1.
> 2. In `compute_flow_view`, add `"top_n": TOP_N_CHILDREN` to the `"params"` dict (§4.2). Change nothing else.
> 3. Create `salaries_terminal/cache.py` exactly as in SPEC §4.3.
> 4. Tests (§11):
>    - in `tests/test_flows.py`, replace `test_in_nba_child_other` with `test_in_nba_full_children`: `in:NBA` has 10 children; the last 4 labels are Chicago Bulls, Philadelphia 76ers, Orlando Magic and Utah Jazz (any order); and their production sums to 248.3 ± 0.5. Also assert the child counts `in:Free Agency` == 14, `out:NBA` == 9, `out:Free Agency` == 7, all for the default view;
>    - add `test_children_sorted` (salaried children non-increasing by production, in every group of the default view);
>    - add `test_params_top_n`;
>    - create `tests/test_cache.py` with one test: two identical `cached_flow_view(...)` calls return the same object (`is`).
> 5. Run `uv run pytest tests/test_flows.py tests/test_cache.py -q`. Every other golden test in `test_flows.py` must still pass, unchanged. If one fails, stop and report; don't edit that test.

## Junior B2: branding (builder)
> **Junior brief B2**
> You own: `salaries_terminal/branding.py` (new), `tests/test_branding.py` (new).
> 1. Write `get_branding()` exactly to SPEC_v0.0.3 §5. Wrap it in `functools.lru_cache(maxsize=1)`. Read the two JSON files with `pathlib` + `json`, relative to this file. Take `full` names from `load_tables()["team"]` (`team_id`, `team_fullname`). Logo URLs are `/assets/logos/<TEAM_ID>.png` and `/assets/logos/conf/<file>`.
> 2. Return only plain `dict`/`str` values (it goes into a `dcc.Store`).
> 3. Tests in `tests/test_branding.py`, per SPEC §11 (two tests). To check that a logo file exists, turn the URL into a path: `PROJECT_ROOT / url.lstrip("/")`, with `PROJECT_ROOT` from `config.py`.
> 4. Run `uv run pytest tests/test_branding.py -q`.

## Tester B (after both builders report)
> **Tester brief B**
> Don't edit any file. Run, and paste the last lines of each:
> 1. `uv run pytest tests/test_flows.py tests/test_cache.py tests/test_branding.py -q`
> 2. `uv run python -c "from salaries_terminal.cache import cached_flow_view as c; import time; t=time.time(); c('BOS','2023-24','2025-26',True,'For team'); a=time.time()-t; t=time.time(); c('BOS','2023-24','2025-26',True,'For team'); print(round(a,2), round(time.time()-t,4))"`: the second number should be about 0.
> 3. `uv run python -c "from salaries_terminal.branding import get_branding as g; b=g(); print(len(b['teams']), len(b['conferences']), b['teams']['POR'])"`: expect 30, 32, and Portland split into city "Portland" and nick "Trail Blazers".
> Report pass or fail per item.

## Gate B
- [ ] All three test files pass; no v0.0.1 golden test was edited apart from the one replacement.
- [ ] The second cached call is effectively instant.
- [ ] Branding shows 30 teams and 32 conferences, with Portland split correctly.

Gate passed → go straight to Phase C. (`tests/test_elements.py` may now fail. Phase C deletes it.)
