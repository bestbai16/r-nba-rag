from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rnba_rag.chunking import build_chunks
from rnba_rag.models import RedditComment, RedditThread


class ChunkingTest(unittest.TestCase):
    def test_build_chunks_includes_submission_and_comments(self) -> None:
        thread = RedditThread(
            id="demo",
            title="Lakers fans react to a big trade",
            selftext="The Lakers might have a new superstar.",
            author="demo_author",
            score=100,
            created_utc=1739030400,
            permalink="https://example.com/thread",
            url="https://example.com/thread",
            season="2024-25",
            team_tags=["Los Angeles Lakers"],
            player_tags=["Luka Doncic"],
            comments=[
                RedditComment(
                    id="c1",
                    body="This is a huge swing and fans are thrilled about the upside.",
                    author="commenter",
                    score=10,
                    created_utc=1739030500,
                    permalink="https://example.com/comment",
                )
            ],
        )

        chunks = build_chunks(thread)

        self.assertEqual(len(chunks), 2)
        self.assertEqual(chunks[0].source_type, "submission")
        self.assertEqual(chunks[1].source_type, "comment")
        self.assertIn("Los Angeles Lakers", chunks[1].team_tags)
        self.assertEqual(chunks[1].player_tags, ["Luka Doncic"])


if __name__ == "__main__":
    unittest.main()
