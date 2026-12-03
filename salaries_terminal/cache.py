import functools
from salaries_terminal.data import load_tables
from salaries_terminal.flows import compute_flow_view


@functools.lru_cache(maxsize=256)
def cached_flow_view(team_id: str, start: str, end: str, separate_fa: bool, outflow_basis: str, metric: str = "production") -> dict:
    return compute_flow_view(load_tables(), team_id, start, end, bool(separate_fa), outflow_basis, metric=metric)