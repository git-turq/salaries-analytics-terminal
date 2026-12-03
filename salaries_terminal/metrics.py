import math

import pandas as pd

from salaries_terminal.config import GAME_SCORE_WEIGHTS


def add_game_score(pts: pd.DataFrame) -> pd.DataFrame:
    result = pts.copy()
    game_score = sum(
        weight * result[col] for col, weight in GAME_SCORE_WEIGHTS.items()
    )
    result["game_score"] = game_score
    result["production"] = result["game_score"] * result["games"]
    result["has_salary"] = result["cash_salary"].notna() & (result["cash_salary"] > 0)
    return result


def per_million(production_sum: float, salary_sum: float):
    if salary_sum is None or salary_sum == 0:
        return None
    if isinstance(salary_sum, float) and math.isnan(salary_sum):
        return None
    return production_sum / (salary_sum / 1_000_000)


def percent_of(part: float, whole: float):
    if whole is None or whole == 0:
        return None
    if isinstance(whole, float) and math.isnan(whole):
        return None
    if part is None:
        return None
    return 100.0 * part / whole


def apply_metric(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    """From v0.0.4b the `production` column means 'the selected metric's season total'."""
    from salaries_terminal.config import METRICS
    if metric == "production":
        return df
    col = METRICS[metric][0]
    result = df.copy()
    result["production"] = result[col] * result["games"]
    return result