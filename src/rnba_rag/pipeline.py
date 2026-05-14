from __future__ import annotations

from rnba_rag.ai import HybridRAGClient
from rnba_rag.chunking import build_chunks
from rnba_rag.config import Settings
from rnba_rag.models import RagAnswer, RedditThread, SearchFilters
from rnba_rag.store import SQLiteVectorStore


class FanSentimentRAG:
    def __init__(self, settings: Settings, store: SQLiteVectorStore | None = None) -> None:
        self.settings = settings
        self.store = store or SQLiteVectorStore(settings.database_path)
        self.ai = HybridRAGClient(
            openai_api_key=settings.openai_api_key,
            embedding_model=settings.embedding_model,
            summary_model=settings.summary_model,
        )

    @property
    def using_openai(self) -> bool:
        return self.ai.using_openai

    @property
    def embedding_backend(self) -> str:
        return self.ai.embedding_backend

    def index_threads(self, threads: list[RedditThread]) -> int:
        chunks = []
        for thread in threads:
            chunks.extend(build_chunks(thread))
        if not chunks:
            return 0

        embeddings = self.ai.embed_texts([chunk.text for chunk in chunks])
        self.store.upsert_chunks(
            chunks=chunks,
            embeddings=embeddings,
            embedding_backend=self.embedding_backend,
        )
        return len(chunks)

    def answer_question(self, question: str, filters: SearchFilters, top_k: int = 6) -> RagAnswer:
        query_embedding = self.ai.embed_texts([question])[0]
        results = self.store.search(
            query_embedding=query_embedding,
            filters=filters,
            top_k=top_k,
            embedding_backend=self.embedding_backend,
        )
        summary = self.ai.summarize(question=question, filters=filters, results=results)
        return RagAnswer(summary=summary, results=results)

