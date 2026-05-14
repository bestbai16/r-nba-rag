from __future__ import annotations

import re

TEAM_ALIASES: dict[str, list[str]] = {
    "Atlanta Hawks": ["atlanta hawks", "atlanta", "hawks", "atl"],
    "Boston Celtics": ["boston celtics", "boston", "celtics", "bos"],
    "Brooklyn Nets": ["brooklyn nets", "brooklyn", "nets", "bkn"],
    "Charlotte Hornets": ["charlotte hornets", "charlotte", "hornets", "cha"],
    "Chicago Bulls": ["chicago bulls", "chicago", "bulls", "chi"],
    "Cleveland Cavaliers": ["cleveland cavaliers", "cleveland", "cavaliers", "cavs", "cle"],
    "Dallas Mavericks": ["dallas mavericks", "dallas", "mavericks", "mavs", "dal"],
    "Denver Nuggets": ["denver nuggets", "denver", "nuggets", "den"],
    "Detroit Pistons": ["detroit pistons", "detroit", "pistons", "det"],
    "Golden State Warriors": ["golden state warriors", "golden state", "warriors", "gsw"],
    "Houston Rockets": ["houston rockets", "houston", "rockets", "hou"],
    "Indiana Pacers": ["indiana pacers", "indiana", "pacers", "ind"],
    "Los Angeles Clippers": ["los angeles clippers", "la clippers", "clippers", "lac"],
    "Los Angeles Lakers": ["los angeles lakers", "la lakers", "lakers", "lal"],
    "Memphis Grizzlies": ["memphis grizzlies", "memphis", "grizzlies", "mem"],
    "Miami Heat": ["miami heat", "miami", "heat", "mia"],
    "Milwaukee Bucks": ["milwaukee bucks", "milwaukee", "bucks", "mil"],
    "Minnesota Timberwolves": ["minnesota timberwolves", "minnesota", "timberwolves", "wolves", "min"],
    "New Orleans Pelicans": ["new orleans pelicans", "new orleans", "pelicans", "pels", "nop"],
    "New York Knicks": ["new york knicks", "new york", "knicks", "nyk"],
    "Oklahoma City Thunder": ["oklahoma city thunder", "oklahoma city", "thunder", "okc"],
    "Orlando Magic": ["orlando magic", "orlando", "magic", "orl"],
    "Philadelphia 76ers": ["philadelphia 76ers", "philadelphia", "76ers", "sixers", "phi"],
    "Phoenix Suns": ["phoenix suns", "phoenix", "suns", "phx"],
    "Portland Trail Blazers": ["portland trail blazers", "portland", "trail blazers", "blazers", "por"],
    "Sacramento Kings": ["sacramento kings", "sacramento", "kings", "sac"],
    "San Antonio Spurs": ["san antonio spurs", "san antonio", "spurs", "sas"],
    "Toronto Raptors": ["toronto raptors", "toronto", "raptors", "tor"],
    "Utah Jazz": ["utah jazz", "utah", "jazz", "uta"],
    "Washington Wizards": ["washington wizards", "washington", "wizards", "was"],
}


def canonicalize_team_tag(team: str) -> str:
    normalized = team.strip().lower()
    for canonical, aliases in TEAM_ALIASES.items():
        if normalized == canonical.lower() or normalized in aliases:
            return canonical
    return team.strip()


def extract_team_tags(text: str) -> list[str]:
    haystack = text.lower()
    matches: list[str] = []
    for canonical, aliases in TEAM_ALIASES.items():
        for alias in aliases:
            pattern = rf"\b{re.escape(alias.lower())}\b"
            if re.search(pattern, haystack):
                matches.append(canonical)
                break
    return sorted(set(matches))


def normalize_player_tags(players: list[str] | None) -> list[str]:
    if not players:
        return []
    cleaned = {player.strip() for player in players if player.strip()}
    return sorted(cleaned)
