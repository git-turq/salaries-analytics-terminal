import re
from pathlib import Path

from salaries_terminal.branding import get_branding
from salaries_terminal.config import PROJECT_ROOT

branding = get_branding()


def test_teams():
    teams = branding["teams"]
    assert len(teams) == 30, f"Expected 30 teams, got {len(teams)}"
    for tid, info in teams.items():
        assert re.match(r"^#[0-9A-Fa-f]{6}$", info["strong"]), \
            f"{tid}: strong {info['strong']!r} not a hex colour"
        assert re.match(r"^#[0-9A-Fa-f]{6}$", info["tint"]), \
            f"{tid}: tint {info['tint']!r} not a hex colour"
        assert info["city"] + " " + info["nick"] == info["full"], \
            f"{tid}: '{info['city']} {info['nick']}' != '{info['full']}'"
        logo_path = PROJECT_ROOT / info["logo"].lstrip("/")
        assert logo_path.exists(), f"{tid}: logo not found at {logo_path}"


def test_conferences():
    confs = branding["conferences"]
    for name, info in confs.items():
        logo_path = PROJECT_ROOT / info["logo"].lstrip("/")
        assert logo_path.exists(), \
            f"Conference {name!r}: logo not found at {logo_path}"

    assert "ACC" in confs, "ACC missing"
    assert "SEC" in confs, "SEC missing"
    assert "Big Ten" in confs, "Big Ten missing"


def test_leagues_branding():
    import json

    leagues = branding["leagues"]
    assert len(leagues) == 34, f"Expected 34 leagues, got {len(leagues)}"
    branding_dir = Path(__file__).resolve().parent.parent / "salaries_terminal" / "branding"
    with open(branding_dir / "league_branding.json") as f:
        lb = json.load(f)
    israeli_names = [v["name"] for v in lb.values() if v["logo"] is None]
    assert len(israeli_names) == 1
    israeli_key = israeli_names[0]
    for name, info in leagues.items():
        if info["logo"] is None:
            assert name == israeli_key, f"Only {israeli_key} should have None logo, got {name}"
        else:
            logo_path = PROJECT_ROOT / info["logo"].lstrip("/")
            assert logo_path.exists(), f"League {name!r}: logo not found at {logo_path}"