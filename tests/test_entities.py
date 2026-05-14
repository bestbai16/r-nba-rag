from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rnba_rag.entities import canonicalize_team_tag, extract_team_tags, normalize_player_tags


class EntitiesTest(unittest.TestCase):
    def test_extract_team_tags(self) -> None:
        text = "The Lakers looked better than the Celtics, but Denver still scares everyone."
        tags = extract_team_tags(text)
        self.assertEqual(tags, ["Boston Celtics", "Denver Nuggets", "Los Angeles Lakers"])

    def test_canonicalize_team_tag(self) -> None:
        self.assertEqual(canonicalize_team_tag("mavs"), "Dallas Mavericks")

    def test_normalize_player_tags(self) -> None:
        players = normalize_player_tags([" Luka Doncic ", "LeBron James", "Luka Doncic"])
        self.assertEqual(players, ["LeBron James", "Luka Doncic"])


if __name__ == "__main__":
    unittest.main()
