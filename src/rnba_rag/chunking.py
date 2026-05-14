from __future__ import annotations

import re
from datetime import datetime, timezone

from rnba_rag.entities import extract_team_tags
from rnba_rag.models import DocumentChunk, RedditThread


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def _iso_date(created_utc: int) -> str:
    return datetime.fromtimestamp(created_utc, tz=timezone.utc).date().isoformat()


def build_chunks(thread: RedditThread, max_comment_chars: int = 1200) -> list[DocumentChunk]:
    title = _clean_text(thread.title)
    selftext = _clean_text(thread.selftext)
    base_team_tags = sorted(set(thread.team_tags) | set(extract_team_tags(f"{title} {selftext}")))
    chunks: list[DocumentChunk] = []

    chunks.append(
        DocumentChunk(
            id=f"{thread.id}-submission",
            thread_id=thread.id,
            source_type="submission",
            title=title,
            text=f"Thread title: {title}\nPost body: {selftext or '(no body)'}",
            author=thread.author,
            subreddit=thread.subreddit,
            season=thread.season,
            team_tags=base_team_tags,
            player_tags=thread.player_tags,
            created_utc=thread.created_utc,
            created_date=_iso_date(thread.created_utc),
            score=thread.score,
            permalink=thread.permalink,
            url=thread.url,
        )
    )

    for comment in thread.comments:
        body = _clean_text(comment.body)
        if len(body) < 20:
            continue
        text = f"{title}\n{body}"
        comment_team_tags = sorted(set(base_team_tags) | set(extract_team_tags(text)))
        chunks.append(
            DocumentChunk(
                id=f"{thread.id}-comment-{comment.id}",
                thread_id=thread.id,
                source_type="comment",
                title=title,
                text=f"Thread title: {title}\nComment: {_truncate(body, max_comment_chars)}",
                author=comment.author,
                subreddit=thread.subreddit,
                season=thread.season,
                team_tags=comment_team_tags,
                player_tags=thread.player_tags,
                created_utc=comment.created_utc,
                created_date=_iso_date(comment.created_utc),
                score=comment.score,
                permalink=comment.permalink or thread.permalink,
                url=thread.url,
            )
        )

    return chunks

