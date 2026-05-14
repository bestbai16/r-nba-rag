from __future__ import annotations

from datetime import datetime, timedelta, timezone

from rnba_rag.entities import extract_team_tags, normalize_player_tags
from rnba_rag.models import RedditComment, RedditThread


def _ensure_url(path: str) -> str:
    if path.startswith("http://") or path.startswith("https://"):
        return path
    return f"https://www.reddit.com{path}"


def _date_to_timestamp(value: str | None, end_of_day: bool = False) -> int | None:
    if not value:
        return None
    dt = datetime.fromisoformat(value).replace(tzinfo=timezone.utc)
    if end_of_day:
        dt = dt + timedelta(days=1) - timedelta(seconds=1)
    return int(dt.timestamp())


class RedditFetcher:
    def __init__(self, client_id: str, client_secret: str, user_agent: str, subreddit: str = "nba") -> None:
        if not client_id or not client_secret:
            raise RuntimeError("Reddit credentials are required for live ingestion.")
        import praw

        self.reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent,
            check_for_async=False,
        )
        self.subreddit = subreddit

    def search_threads(
        self,
        query: str,
        season: str | None,
        team_tags: list[str],
        player_tags: list[str],
        start_date: str | None,
        end_date: str | None,
        limit: int = 15,
    ) -> list[RedditThread]:
        results: list[RedditThread] = []
        start_ts = _date_to_timestamp(start_date)
        end_ts = _date_to_timestamp(end_date, end_of_day=True)

        subreddit = self.reddit.subreddit(self.subreddit)
        for submission in subreddit.search(query, sort="new", limit=limit):
            created_utc = int(submission.created_utc)
            if start_ts is not None and created_utc < start_ts:
                continue
            if end_ts is not None and created_utc > end_ts:
                continue

            combined_text = f"{submission.title}\n{submission.selftext or ''}"
            submission_team_tags = sorted(set(team_tags) | set(extract_team_tags(combined_text)))
            submission_player_tags = normalize_player_tags(player_tags)

            comments: list[RedditComment] = []
            submission.comments.replace_more(limit=0)
            for comment in submission.comments.list():
                body = getattr(comment, "body", "")
                if not body or body in {"[deleted]", "[removed]"}:
                    continue
                author = None if comment.author is None else str(comment.author)
                comments.append(
                    RedditComment(
                        id=comment.id,
                        body=body,
                        author=author,
                        score=getattr(comment, "score", None),
                        created_utc=int(comment.created_utc),
                        permalink=_ensure_url(comment.permalink),
                        parent_id=getattr(comment, "parent_id", None),
                    )
                )

            author = None if submission.author is None else str(submission.author)
            results.append(
                RedditThread(
                    id=submission.id,
                    title=submission.title,
                    selftext=submission.selftext or "",
                    author=author,
                    score=getattr(submission, "score", None),
                    created_utc=created_utc,
                    permalink=_ensure_url(submission.permalink),
                    url=getattr(submission, "url", _ensure_url(submission.permalink)),
                    subreddit=self.subreddit,
                    season=season,
                    team_tags=submission_team_tags,
                    player_tags=submission_player_tags,
                    query=query,
                    comments=comments,
                )
            )
        return results

