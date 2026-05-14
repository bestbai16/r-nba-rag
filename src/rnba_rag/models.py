from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class RedditComment:
    id: str
    body: str
    author: str | None
    score: int | None
    created_utc: int
    permalink: str
    parent_id: str | None = None


@dataclass(slots=True)
class RedditThread:
    id: str
    title: str
    selftext: str
    author: str | None
    score: int | None
    created_utc: int
    permalink: str
    url: str
    subreddit: str = "nba"
    season: str | None = None
    team_tags: list[str] = field(default_factory=list)
    player_tags: list[str] = field(default_factory=list)
    query: str | None = None
    comments: list[RedditComment] = field(default_factory=list)


@dataclass(slots=True)
class DocumentChunk:
    id: str
    thread_id: str
    source_type: str
    title: str
    text: str
    author: str | None
    subreddit: str
    season: str | None
    team_tags: list[str]
    player_tags: list[str]
    created_utc: int
    created_date: str
    score: int | None
    permalink: str
    url: str


@dataclass(slots=True)
class SearchFilters:
    season: str | None = None
    team: str | None = None
    player: str | None = None
    start_date: str | None = None
    end_date: str | None = None

    def description(self) -> str:
        parts = []
        if self.season:
            parts.append(f"season={self.season}")
        if self.team:
            parts.append(f"team={self.team}")
        if self.player:
            parts.append(f"player={self.player}")
        if self.start_date:
            parts.append(f"from={self.start_date}")
        if self.end_date:
            parts.append(f"to={self.end_date}")
        return ", ".join(parts) if parts else "none"


@dataclass(slots=True)
class SearchResult:
    id: str
    title: str
    text: str
    source_type: str
    season: str | None
    team_tags: list[str]
    player_tags: list[str]
    created_date: str
    score: int | None
    permalink: str
    url: str
    similarity: float


@dataclass(slots=True)
class RagAnswer:
    summary: str
    results: list[SearchResult]

