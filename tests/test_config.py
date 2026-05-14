from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rnba_rag.config import Settings


class SettingsTest(unittest.TestCase):
    def test_has_reddit_credentials_false_when_missing(self) -> None:
        settings = Settings(
            openai_api_key=None,
            reddit_client_id=None,
            reddit_client_secret=None,
            reddit_user_agent="rnba-rag/0.1 by anonymous",
            embedding_model="text-embedding-3-small",
            summary_model="gpt-5.4-mini",
            database_path=Path("data/test.db"),
        )
        self.assertFalse(settings.has_reddit_credentials)

    def test_has_reddit_credentials_true_when_present(self) -> None:
        settings = Settings(
            openai_api_key=None,
            reddit_client_id="client-id",
            reddit_client_secret="client-secret",
            reddit_user_agent="rnba-rag/0.1 by anonymous",
            embedding_model="text-embedding-3-small",
            summary_model="gpt-5.4-mini",
            database_path=Path("data/test.db"),
        )
        self.assertTrue(settings.has_reddit_credentials)


if __name__ == "__main__":
    unittest.main()
