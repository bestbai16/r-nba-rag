from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Sequence

import numpy as np

from rnba_rag.models import DocumentChunk, SearchFilters, SearchResult


class SQLiteVectorStore:
    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS chunks (
                    id TEXT PRIMARY KEY,
                    thread_id TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    text TEXT NOT NULL,
                    author TEXT,
                    subreddit TEXT NOT NULL,
                    season TEXT,
                    team_tags TEXT NOT NULL,
                    player_tags TEXT NOT NULL,
                    created_utc INTEGER NOT NULL,
                    created_date TEXT NOT NULL,
                    score INTEGER,
                    permalink TEXT,
                    url TEXT,
                    embedding_backend TEXT NOT NULL,
                    embedding TEXT NOT NULL
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_chunks_created_date ON chunks(created_date)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_chunks_season ON chunks(season)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_chunks_backend ON chunks(embedding_backend)"
            )

    def upsert_chunks(
        self,
        chunks: Sequence[DocumentChunk],
        embeddings: Sequence[Sequence[float]],
        embedding_backend: str,
    ) -> None:
        payload = []
        for chunk, embedding in zip(chunks, embeddings, strict=True):
            payload.append(
                {
                    "id": chunk.id,
                    "thread_id": chunk.thread_id,
                    "source_type": chunk.source_type,
                    "title": chunk.title,
                    "text": chunk.text,
                    "author": chunk.author,
                    "subreddit": chunk.subreddit,
                    "season": chunk.season,
                    "team_tags": json.dumps(chunk.team_tags),
                    "player_tags": json.dumps(chunk.player_tags),
                    "created_utc": chunk.created_utc,
                    "created_date": chunk.created_date,
                    "score": chunk.score,
                    "permalink": chunk.permalink,
                    "url": chunk.url,
                    "embedding_backend": embedding_backend,
                    "embedding": json.dumps(list(embedding)),
                }
            )

        with self._connect() as connection:
            connection.executemany(
                """
                INSERT INTO chunks (
                    id, thread_id, source_type, title, text, author, subreddit, season,
                    team_tags, player_tags, created_utc, created_date, score, permalink,
                    url, embedding_backend, embedding
                )
                VALUES (
                    :id, :thread_id, :source_type, :title, :text, :author, :subreddit, :season,
                    :team_tags, :player_tags, :created_utc, :created_date, :score, :permalink,
                    :url, :embedding_backend, :embedding
                )
                ON CONFLICT(id) DO UPDATE SET
                    thread_id=excluded.thread_id,
                    source_type=excluded.source_type,
                    title=excluded.title,
                    text=excluded.text,
                    author=excluded.author,
                    subreddit=excluded.subreddit,
                    season=excluded.season,
                    team_tags=excluded.team_tags,
                    player_tags=excluded.player_tags,
                    created_utc=excluded.created_utc,
                    created_date=excluded.created_date,
                    score=excluded.score,
                    permalink=excluded.permalink,
                    url=excluded.url,
                    embedding_backend=excluded.embedding_backend,
                    embedding=excluded.embedding
                """,
                payload,
            )

    def clear(self) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM chunks")

    def search(
        self,
        query_embedding: Sequence[float],
        filters: SearchFilters,
        top_k: int,
        embedding_backend: str,
    ) -> list[SearchResult]:
        sql = ["SELECT * FROM chunks WHERE embedding_backend = ?"]
        params: list[object] = [embedding_backend]
        if filters.season:
            sql.append("AND season = ?")
            params.append(filters.season)
        if filters.start_date:
            sql.append("AND created_date >= ?")
            params.append(filters.start_date)
        if filters.end_date:
            sql.append("AND created_date <= ?")
            params.append(filters.end_date)

        with self._connect() as connection:
            rows = connection.execute(" ".join(sql), params).fetchall()

        candidates = []
        for row in rows:
            team_tags = json.loads(row["team_tags"])
            player_tags = json.loads(row["player_tags"])
            if filters.team and filters.team not in team_tags:
                continue
            if filters.player and filters.player not in player_tags:
                continue
            candidates.append((row, team_tags, player_tags))

        if not candidates:
            return []

        query_vector = self._normalize(np.array(query_embedding, dtype=float))
        ranked: list[SearchResult] = []
        for row, team_tags, player_tags in candidates:
            embedding = self._normalize(np.array(json.loads(row["embedding"]), dtype=float))
            similarity = float(np.dot(query_vector, embedding))
            ranked.append(
                SearchResult(
                    id=row["id"],
                    title=row["title"],
                    text=row["text"],
                    source_type=row["source_type"],
                    season=row["season"],
                    team_tags=team_tags,
                    player_tags=player_tags,
                    created_date=row["created_date"],
                    score=row["score"],
                    permalink=row["permalink"] or "",
                    url=row["url"] or "",
                    similarity=similarity,
                )
            )

        ranked.sort(key=lambda item: item.similarity, reverse=True)
        return ranked[:top_k]

    def corpus_stats(self) -> dict[str, int]:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT
                    COUNT(*) AS chunks,
                    COUNT(DISTINCT thread_id) AS threads
                FROM chunks
                """
            ).fetchone()
        return {"chunks": int(row["chunks"]), "threads": int(row["threads"])}

    def list_seasons(self) -> list[str]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT DISTINCT season FROM chunks WHERE season IS NOT NULL ORDER BY season"
            ).fetchall()
        return [row["season"] for row in rows if row["season"]]

    def list_tags(self, tag_type: str) -> list[str]:
        column = "team_tags" if tag_type == "team" else "player_tags"
        with self._connect() as connection:
            rows = connection.execute(f"SELECT {column} FROM chunks").fetchall()
        tags: set[str] = set()
        for row in rows:
            tags.update(json.loads(row[column]))
        return sorted(tags)

    @staticmethod
    def _normalize(vector: np.ndarray) -> np.ndarray:
        norm = np.linalg.norm(vector)
        if norm == 0:
            return vector
        return vector / norm
