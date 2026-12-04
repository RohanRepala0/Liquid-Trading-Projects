"""The 30 NBA teams: tricode, full name, and the aliases each source uses."""
from __future__ import annotations

TEAMS = {
    "ATL": "Atlanta Hawks", "BKN": "Brooklyn Nets", "BOS": "Boston Celtics",
    "CHA": "Charlotte Hornets", "CHI": "Chicago Bulls", "CLE": "Cleveland Cavaliers",
    "DAL": "Dallas Mavericks", "DEN": "Denver Nuggets", "DET": "Detroit Pistons",
    "GSW": "Golden State Warriors", "HOU": "Houston Rockets", "IND": "Indiana Pacers",
    "LAC": "Los Angeles Clippers", "LAL": "Los Angeles Lakers", "MEM": "Memphis Grizzlies",
    "MIA": "Miami Heat", "MIL": "Milwaukee Bucks", "MIN": "Minnesota Timberwolves",
    "NOP": "New Orleans Pelicans", "NYK": "New York Knicks", "OKC": "Oklahoma City Thunder",
    "ORL": "Orlando Magic", "PHI": "Philadelphia 76ers", "PHX": "Phoenix Suns",
    "POR": "Portland Trail Blazers", "SAC": "Sacramento Kings", "SAS": "San Antonio Spurs",
    "TOR": "Toronto Raptors", "UTA": "Utah Jazz", "WAS": "Washington Wizards",
}
ALIASES = {"BRK": "BKN", "GS": "GSW", "NO": "NOP", "NOR": "NOP", "NY": "NYK", "PHO": "PHX",
           "SA": "SAS", "UTAH": "UTA", "WSH": "WAS", "CHO": "CHA"}
_BY_NAME = {v.lower(): k for k, v in TEAMS.items()}


def tricode(value) -> str | None:
    """'PHI', 'phi', 'Philadelphia 76ers' or an SGO teamID like 'PHILADELPHIA_76ERS_NBA' -> 'PHI'."""
    if not value:
        return None
    s = str(value).strip()
    up = s.upper()
    if up in TEAMS:
        return up
    if up in ALIASES:
        return ALIASES[up]
    if s.lower() in _BY_NAME:
        return _BY_NAME[s.lower()]
    if up.endswith("_NBA"):
        from cold_start_usage.config import team_abbr   # the usage project's SGO teamID map
        return team_abbr(up)
    return None
