from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rnba_rag.config import get_settings
from rnba_rag.entities import canonicalize_team_tag
from rnba_rag.pipeline import FanSentimentRAG
from rnba_rag.reddit_client import RedditFetcher


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest r/nba threads into the local RAG index.")
    parser.add_argument("--query", required=True, help="Reddit search query")
    parser.add_argument("--season", help="Season label such as 2024-25")
    parser.add_argument("--team", action="append", default=[], help="Canonical or alias team tag")
    parser.add_argument("--player", action="append", default=[], help="Player tag")
    parser.add_argument("--start-date", help="Lower bound in YYYY-MM-DD format")
    parser.add_argument("--end-date", help="Upper bound in YYYY-MM-DD format")
    parser.add_argument("--limit", type=int, default=15, help="Maximum submissions to fetch")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings = get_settings()
    fetcher = RedditFetcher(
        client_id=settings.reddit_client_id or "",
        client_secret=settings.reddit_client_secret or "",
        user_agent=settings.reddit_user_agent,
        subreddit=settings.subreddit,
    )
    threads = fetcher.search_threads(
        query=args.query,
        season=args.season,
        team_tags=[canonicalize_team_tag(team) for team in args.team],
        player_tags=args.player,
        start_date=args.start_date,
        end_date=args.end_date,
        limit=args.limit,
    )

    pipeline = FanSentimentRAG(settings=settings)
    chunk_count = pipeline.index_threads(threads)
    print(
        f"Fetched {len(threads)} threads and indexed {chunk_count} chunks "
        f"using {pipeline.embedding_backend}."
    )


if __name__ == "__main__":
    main()

