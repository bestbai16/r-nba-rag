from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


@dataclass(frozen=True, slots=True)
class Settings:
    openai_api_key: str | None
    reddit_client_id: str | None
    reddit_client_secret: str | None
    reddit_user_agent: str
    embedding_model: str
    summary_model: str
    database_path: Path
    subreddit: str = "nba"

    @property
    def has_reddit_credentials(self) -> bool:
        return bool(self.reddit_client_id and self.reddit_client_secret)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    root = Path(__file__).resolve().parents[2]
    _load_env_file(root / ".env")

    db_path = os.getenv("RNBA_DB_PATH", str(root / "data" / "rnba_sentiment.db"))

    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        reddit_client_id=os.getenv("REDDIT_CLIENT_ID"),
        reddit_client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
        reddit_user_agent=os.getenv(
            "REDDIT_USER_AGENT",
            "rnba-rag/0.1 by anonymous",
        ),
        embedding_model=os.getenv("RNBA_EMBEDDING_MODEL", "text-embedding-3-small"),
        summary_model=os.getenv("RNBA_SUMMARY_MODEL", "gpt-5.4-mini"),
        database_path=Path(db_path),
    )
