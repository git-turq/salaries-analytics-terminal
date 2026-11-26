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