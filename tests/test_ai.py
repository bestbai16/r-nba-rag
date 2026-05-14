from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rnba_rag.ai import HybridRAGClient
from rnba_rag.models import SearchFilters, SearchResult


class _FakeEmbeddingsFailure:
    def create(self, **_kwargs: object) -> object:
        raise RuntimeError("quota exhausted")


class _FakeResponsesFailure:
    def create(self, **_kwargs: object) -> object:
        raise RuntimeError("responses unavailable")


class _FakeClientEmbeddingsFailure:
    def __init__(self) -> None:
        self.embeddings = _FakeEmbeddingsFailure()
        self.responses = _FakeResponsesFailure()


class _FakeEmbeddingsSuccess:
    def create(self, **_kwargs: object) -> object:
        return SimpleNamespace(data=[SimpleNamespace(embedding=[0.25, 0.75])])


class _FakeClientSummaryFailure:
    def __init__(self) -> None:
        self.embeddings = _FakeEmbeddingsSuccess()
        self.responses = _FakeResponsesFailure()


class HybridRAGClientTest(unittest.TestCase):
    def test_embedding_failure_falls_back_to_local_hashing(self) -> None:
        client = HybridRAGClient(
            openai_api_key=None,
            embedding_model="text-embedding-3-small",
            summary_model="gpt-5.4-mini",
        )
        client._client = _FakeClientEmbeddingsFailure()

        embeddings = client.embed_texts(["Lakers fans are hopeful."])

        self.assertEqual(len(embeddings), 1)
        self.assertEqual(len(embeddings[0]), 256)
        self.assertFalse(client.using_openai)
        self.assertIn("embedding failed", client.last_error or "")

    def test_summary_failure_falls_back_to_digest(self) -> None:
        client = HybridRAGClient(
            openai_api_key=None,
            embedding_model="text-embedding-3-small",
            summary_model="gpt-5.4-mini",
        )
        client._client = _FakeClientSummaryFailure()

        summary = client.summarize(
            question="How do fans feel about the Lakers?",
            filters=SearchFilters(team="Los Angeles Lakers"),
            results=[
                SearchResult(
                    id="1",
                    title="Lakers thread",
                    text="Thread title: Lakers thread\nComment: Fans love the upside but worry about defense.",
                    source_type="comment",
                    season="2024-25",
                    team_tags=["Los Angeles Lakers"],
                    player_tags=["Luka Doncic"],
                    created_date="2025-02-08",
                    score=100,
                    permalink="https://example.com",
                    url="https://example.com",
                    similarity=0.9,
                )
            ],
        )

        self.assertIn("retrieval-only digest", summary)
        self.assertIn("summary failed", client.last_error or "")


if __name__ == "__main__":
    unittest.main()
