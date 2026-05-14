from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rnba_rag.config import Settings, get_settings
from rnba_rag.entities import canonicalize_team_tag
from rnba_rag.models import RagAnswer, SearchFilters
from rnba_rag.pipeline import FanSentimentRAG
from rnba_rag.reddit_client import RedditFetcher
from rnba_rag.store import SQLiteVectorStore

DEFAULT_QUESTION = "How do fans feel about Luka Doncic joining the Lakers?"
DEFAULT_INGEST_QUERY = "Luka Doncic trade"
DEFAULT_INGEST_TEAMS = "Los Angeles Lakers, Dallas Mavericks"
DEFAULT_INGEST_PLAYERS = "Luka Doncic"


def _format_label(options: list[str]) -> list[str]:
    return ["All"] + options


def _parse_csv_tags(raw_value: str) -> list[str]:
    return [item.strip() for item in raw_value.split(",") if item.strip()]


def _load_dependencies() -> tuple[Settings, SQLiteVectorStore, FanSentimentRAG]:
    settings = get_settings()
    store = SQLiteVectorStore(settings.database_path)
    pipeline = FanSentimentRAG(settings=settings, store=store)
    return settings, store, pipeline


def _show_flash_messages() -> None:
    status_message = st.session_state.pop("ingest_status", None)
    if status_message:
        st.success(status_message)

    status_error = st.session_state.pop("ingest_error", None)
    if status_error:
        st.error(status_error)


def _render_live_ingestion_panel(settings: Settings, pipeline: FanSentimentRAG) -> None:
    with st.expander("Load live r/nba data", expanded=False):
        st.write(
            "Fetch fresh Reddit threads into the local index. "
            "This uses the `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, and "
            "`REDDIT_USER_AGENT` values from your `.env` file."
        )
        with st.form("reddit_ingest_form"):
            ingest_query = st.text_input(
                "Reddit search query",
                value=DEFAULT_INGEST_QUERY,
                help="Examples: `Luka Doncic trade`, `Knicks Pacers`, `Wembanyama`",
            )
            ingest_season = st.text_input(
                "Season label",
                value="2024-25",
                help="Optional label for metadata filtering later.",
            )
            ingest_teams = st.text_input(
                "Teams",
                value=DEFAULT_INGEST_TEAMS,
                help="Comma-separated canonical names or aliases.",
            )
            ingest_players = st.text_input(
                "Players",
                value=DEFAULT_INGEST_PLAYERS,
                help="Comma-separated player names.",
            )
            ingest_limit = st.slider("Submission limit", min_value=5, max_value=50, value=15)
            ingest_use_dates = st.checkbox("Restrict by date range", value=False)
            ingest_start_date = None
            ingest_end_date = None
            if ingest_use_dates:
                ingest_start_date = st.date_input("Ingest start date", value=date(2025, 1, 1))
                ingest_end_date = st.date_input("Ingest end date", value=date.today())
            fetch_live_data = st.form_submit_button("Fetch from Reddit", type="secondary")

        if fetch_live_data:
            _handle_live_ingestion(
                settings=settings,
                pipeline=pipeline,
                ingest_query=ingest_query,
                ingest_season=ingest_season,
                ingest_teams=ingest_teams,
                ingest_players=ingest_players,
                ingest_limit=ingest_limit,
                ingest_start_date=ingest_start_date,
                ingest_end_date=ingest_end_date,
            )


def _handle_live_ingestion(
    settings: Settings,
    pipeline: FanSentimentRAG,
    ingest_query: str,
    ingest_season: str,
    ingest_teams: str,
    ingest_players: str,
    ingest_limit: int,
    ingest_start_date: date | None,
    ingest_end_date: date | None,
) -> None:
    if not settings.has_reddit_credentials:
        st.error(
            "Missing Reddit API credentials in `.env`. Add `REDDIT_CLIENT_ID`, "
            "`REDDIT_CLIENT_SECRET`, and a descriptive `REDDIT_USER_AGENT`, then retry."
        )
        return

    if not ingest_query.strip():
        st.error("Enter a Reddit search query before fetching live data.")
        return

    fetcher = RedditFetcher(
        client_id=settings.reddit_client_id or "",
        client_secret=settings.reddit_client_secret or "",
        user_agent=settings.reddit_user_agent,
        subreddit=settings.subreddit,
    )
    with st.spinner("Fetching Reddit threads and indexing them..."):
        try:
            threads = fetcher.search_threads(
                query=ingest_query.strip(),
                season=ingest_season.strip() or None,
                team_tags=[
                    canonicalize_team_tag(team)
                    for team in _parse_csv_tags(ingest_teams)
                ],
                player_tags=_parse_csv_tags(ingest_players),
                start_date=None if ingest_start_date is None else ingest_start_date.isoformat(),
                end_date=None if ingest_end_date is None else ingest_end_date.isoformat(),
                limit=ingest_limit,
            )
            chunk_count = pipeline.index_threads(threads)
        except Exception as exc:
            st.session_state["ingest_error"] = f"Live Reddit ingestion failed: {exc}"
        else:
            st.session_state["ingest_status"] = (
                f"Fetched {len(threads)} threads and indexed {chunk_count} chunks "
                f"from r/{settings.subreddit}."
            )
        st.rerun()


def _load_corpus_options(store: SQLiteVectorStore) -> tuple[dict[str, int], list[str], list[str], list[str]]:
    stats = store.corpus_stats()
    seasons = _format_label(store.list_seasons())
    teams = _format_label(store.list_tags("team"))
    players = _format_label(store.list_tags("player"))
    return stats, seasons, teams, players


def _render_sidebar(
    settings: Settings,
    pipeline: FanSentimentRAG,
    stats: dict[str, int],
    seasons: list[str],
    teams: list[str],
    players: list[str],
) -> tuple[SearchFilters, int]:
    with st.sidebar:
        st.subheader("Corpus")
        st.metric("Indexed chunks", stats["chunks"])
        st.metric("Threads", stats["threads"])
        st.caption(f"Embedding backend: `{pipeline.embedding_backend}`")
        if not pipeline.using_openai:
            st.warning(
                "`OPENAI_API_KEY` is not set or unavailable. "
                "The app is running in retrieval-only fallback mode."
            )
        if not settings.has_reddit_credentials:
            st.info("Add Reddit API credentials to `.env` when you want to fetch live `r/nba` threads.")

        st.subheader("Filters")
        season = st.selectbox("Season", seasons, index=0)
        team = st.selectbox("Team", teams, index=0)
        player = st.selectbox("Player", players, index=0)
        use_date_window = st.checkbox("Filter by date range", value=False)
        start_date = None
        end_date = None
        if use_date_window:
            start_date = st.date_input("Start date", value=date(2024, 10, 1))
            end_date = st.date_input("End date", value=date.today())
        top_k = st.slider("Retrieved chunks", min_value=3, max_value=12, value=6)

    filters = SearchFilters(
        season=None if season == "All" else season,
        team=None if team == "All" else team,
        player=None if player == "All" else player,
        start_date=None if start_date is None else start_date.isoformat(),
        end_date=None if end_date is None else end_date.isoformat(),
    )
    return filters, top_k


def _render_results(answer: RagAnswer) -> None:
    st.subheader("Summary")
    st.markdown(answer.summary)

    st.subheader("Retrieved evidence")
    if not answer.results:
        st.info("No chunks matched the current filters.")
        return

    for result in answer.results:
        header = f"{result.title} ({result.created_date}, similarity {result.similarity:.3f})"
        with st.expander(header):
            st.write(result.text)
            st.caption(
                f"Season: {result.season or 'Unknown'} | "
                f"Teams: {', '.join(result.team_tags) or 'None'} | "
                f"Players: {', '.join(result.player_tags) or 'None'}"
            )
            if result.permalink:
                st.markdown(f"[Open source thread]({result.permalink})")


def main() -> None:
    settings, store, pipeline = _load_dependencies()

    st.set_page_config(page_title="r/nba Fan Sentiment RAG", layout="wide")
    st.title("r/nba Fan Sentiment RAG")
    st.caption("Explore how fan narratives shift across trades, games, and player arcs.")

    _show_flash_messages()
    _render_live_ingestion_panel(settings=settings, pipeline=pipeline)

    stats, seasons, teams, players = _load_corpus_options(store)
    filters, top_k = _render_sidebar(
        settings=settings,
        pipeline=pipeline,
        stats=stats,
        seasons=seasons,
        teams=teams,
        players=players,
    )

    question = st.text_area(
        "Ask about fan sentiment",
        value=DEFAULT_QUESTION,
        height=120,
    )

    if st.button("Analyze sentiment", type="primary"):
        if stats["chunks"] == 0:
            st.error("The index is empty. Run `python scripts/seed_demo_data.py` first.")
            return

        with st.spinner("Retrieving evidence and generating summary..."):
            answer = pipeline.answer_question(question=question, filters=filters, top_k=top_k)
        _render_results(answer)


if __name__ == "__main__":
    main()
