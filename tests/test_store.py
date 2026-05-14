from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rnba_rag.models import DocumentChunk
from rnba_rag.store import SQLiteVectorStore


class StoreTest(unittest.TestCase):
    def test_clear_removes_all_chunks(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            store = SQLiteVectorStore(Path(temp_dir) / "test.db")
            chunk = DocumentChunk(
                id="chunk-1",
                thread_id="thread-1",
                source_type="submission",
                title="Test title",
                text="Test body",
                author="tester",
                subreddit="nba",
                season="2024-25",
                team_tags=["Los Angeles Lakers"],
                player_tags=["Luka Doncic"],
                created_utc=1739030400,
                created_date="2025-02-08",
                score=123,
                permalink="https://example.com/thread",
                url="https://example.com/thread",
            )
            store.upsert_chunks(
                chunks=[chunk],
                embeddings=[[1.0, 0.0, 0.0]],
                embedding_backend="local:test",
            )

            self.assertEqual(store.corpus_stats(), {"chunks": 1, "threads": 1})

            store.clear()

            self.assertEqual(store.corpus_stats(), {"chunks": 0, "threads": 0})


if __name__ == "__main__":
    unittest.main()
