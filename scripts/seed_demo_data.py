from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rnba_rag.config import get_settings
from rnba_rag.models import RedditComment, RedditThread
from rnba_rag.pipeline import FanSentimentRAG


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed the local index with synthetic Reddit threads.")
    parser.add_argument(
        "--dataset",
        default=str(ROOT / "data" / "demo_threads.json"),
        help="Path to a JSON dataset in the demo thread format.",
    )
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Delete existing chunks from the current SQLite index before seeding.",
    )
    return parser.parse_args()


def _iso_to_utc(value: str) -> int:
    return int(datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp())


def load_demo_threads(path: Path) -> list[RedditThread]:
    raw_threads = json.loads(path.read_text(encoding="utf-8"))
    threads: list[RedditThread] = []
    for item in raw_threads:
        comments = [
            RedditComment(
                id=comment["id"],
                body=comment["body"],
                author=comment.get("author"),
                score=comment.get("score"),
                created_utc=_iso_to_utc(comment["created_at"]),
                permalink=comment["permalink"],
            )
            for comment in item.get("comments", [])
        ]
        threads.append(
            RedditThread(
                id=item["id"],
                title=item["title"],
                selftext=item.get("selftext", ""),
                author=item.get("author"),
                score=item.get("score"),
                created_utc=_iso_to_utc(item["created_at"]),
                permalink=item["permalink"],
                url=item["url"],
                season=item.get("season"),
                team_tags=item.get("team_tags", []),
                player_tags=item.get("player_tags", []),
                comments=comments,
            )
        )
    return threads


def main() -> None:
    args = parse_args()
    settings = get_settings()
    pipeline = FanSentimentRAG(settings=settings)
    if args.clear:
        pipeline.store.clear()
    dataset_path = Path(args.dataset)
    if not dataset_path.is_absolute():
        dataset_path = ROOT / dataset_path
    threads = load_demo_threads(dataset_path)
    chunk_count = pipeline.index_threads(threads)
    print(
        f"Indexed {chunk_count} chunks from {dataset_path} into {settings.database_path} "
        f"using {pipeline.embedding_backend}."
    )


if __name__ == "__main__":
    main()
