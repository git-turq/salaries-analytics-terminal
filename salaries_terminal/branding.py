import functools
import json
from pathlib import Path

from salaries_terminal.data import load_tables


@functools.lru_cache(maxsize=1)
def get_branding() -> dict:
    branding_dir = Path(__file__).parent / "branding"

    with open(branding_dir / "team_colors.json") as f:
        team_colors = json.load(f)

    with open(branding_dir / "conference_colors.json") as f:
        conference_colors = json.load(f)

    tables = load_tables()
    team_df = tables["team"]

    full_names = {}
    for _, row in team_df.iterrows():
        full_names[row["team_id"]] = row["team_fullname"]

    teams = {}
    for tid, info in team_colors.items():
        full = full_names[tid]
        teams[tid] = {
            "full": full,
            "city": info["city"],
            "nick": info["nick"],
            "strong": info["strong"],
            "tint": info["tint"],
            "logo": f"/assets/logos/{tid}.png",
        }

    by_full = {v["full"]: k for k, v in teams.items()}

    conferences = {}
    for name, info in conference_colors.items():
        conferences[name] = {
            "color": info["color"],
            "logo": f"/assets/logos/conf/{info['file']}",
        }

    with open(branding_dir / "league_branding.json") as f:
        league_branding = json.load(f)

    leagues = {}
    for code, info in league_branding.items():
        leagues[info["name"]] = {
            "code": code,
            "short": info["short"],
            "country": info["country"],
            "color": info["color"],
            "logo": info["logo"],
        }

    return {
        "teams": teams,
        "by_full": by_full,
        "conferences": conferences,
        "leagues": leagues,
    }