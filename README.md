# r/nba Fan Sentiment RAG

Track how fan narratives change across trades, games, and player storylines on `r/nba` with a lightweight retrieval-augmented generation pipeline.

## Why this project

This project is designed as a portfolio-ready RAG application for sports discourse analysis. It combines:

- retrieval over Reddit submissions and comments
- metadata filtering by season, team, player, and date
- OpenAI-powered synthesis for grounded fan sentiment summaries
- a local synthetic dataset workflow so the app stays useful even before live Reddit API access is approved

## Features

- Ingests Reddit threads and comments from `r/nba`
- Chunks discussions into retrievable evidence blocks
- Embeds the chunks and stores them in a local SQLite-backed vector index
- Filters retrieval by `season`, `team`, `player`, and `date`
- Uses an OpenAI model to summarize fan sentiment with grounded citations
- Ships with both a compact demo corpus and a larger synthetic offline corpus
- Includes a Streamlit UI for live querying and optional in-app Reddit ingestion

## Tech stack

- `PRAW` for Reddit ingestion
- `OpenAI` for embeddings and synthesis
- `SQLite + NumPy` for local vector search and metadata filtering
- `Streamlit` for the exploration UI

## Project layout

```text
.
├── app.py
├── data/demo_threads.json
├── data/expanded_demo_threads.json
├── scripts/
│   ├── generate_expanded_demo_data.py
│   ├── ingest_reddit.py
│   └── seed_demo_data.py
├── src/rnba_rag/
│   ├── ai.py
│   ├── chunking.py
│   ├── config.py
│   ├── entities.py
│   ├── models.py
│   ├── pipeline.py
│   ├── reddit_client.py
│   └── store.py
├── tests/
│   ├── test_ai.py
│   ├── test_chunking.py
│   ├── test_config.py
│   ├── test_entities.py
│   └── test_store.py
```

## Quick start

1. Create a virtual environment and install dependencies.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

2. Copy `.env.example` to `.env` and fill in your API keys if you want live OpenAI summaries or Reddit ingestion.

```bash
cp .env.example .env
```

3. Seed the local index with demo Reddit threads.

```bash
python scripts/seed_demo_data.py
```

If you want a bigger offline corpus before Reddit API approval comes through, generate and seed the expanded synthetic dataset:

```bash
python scripts/generate_expanded_demo_data.py
python scripts/seed_demo_data.py --dataset data/expanded_demo_threads.json --clear
```

4. Launch the app.

```bash
streamlit run app.py
```

5. To pull live data, add Reddit credentials to `.env`, restart the app, and use the `Load live r/nba data` panel at the top of the page.

```env
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=rnba-rag/0.1 by your_reddit_username
```

The app will fetch fresh `r/nba` threads into the local index and immediately make them available in the sidebar filters.

## Example queries

- `How do fans feel about Luka Doncic joining the Lakers?`
- `What concerns keep showing up in Wolves playoff discussions?`
- `How has Thunder fan sentiment changed in 2024-25?`
- `What are the main arguments around the Bucks' title ceiling?`

## Ingest live Reddit data

After you add Reddit API credentials to `.env`, you can ingest real threads either from the app UI or with the CLI:

```bash
python scripts/ingest_reddit.py \
  --query "Luka Doncic trade" \
  --season 2024-25 \
  --team "Los Angeles Lakers" \
  --team "Dallas Mavericks" \
  --player "Luka Doncic" \
  --limit 15
```

Useful options:

- `--start-date YYYY-MM-DD`
- `--end-date YYYY-MM-DD`
- repeated `--team`
- repeated `--player`

Example `.env` for live ingestion:

```env
OPENAI_API_KEY=your_openai_key
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=rnba-rag/0.1 by your_reddit_username
RNBA_EMBEDDING_MODEL=text-embedding-3-small
RNBA_SUMMARY_MODEL=gpt-5.4-mini
RNBA_DB_PATH=data/rnba_sentiment.db
```

## How retrieval works

1. Each submission and comment becomes a chunk with metadata.
2. The app embeds those chunks using `text-embedding-3-small` by default.
3. At query time, it first narrows the candidate pool with metadata filters.
4. It ranks the remaining chunks with cosine similarity.
5. The top matches are passed to a generation model for a grounded sentiment summary.

## Verification

Run the main local checks with:

```bash
python -m unittest discover -s tests
python -m compileall app.py src scripts tests
```

## Notes

- If `OPENAI_API_KEY` is missing, or OpenAI requests fail because of quota/network/auth issues, the app falls back to local hashed embeddings plus a retrieval-only digest. That keeps the demo usable, but full RAG summaries require a working OpenAI account.
- If you switch embedding backends, re-run indexing so the corpus and query embeddings use the same representation.
- Keep `.env` local. It is intentionally ignored so API keys and secrets do not get committed.
- This repo is intentionally lightweight so it is easy to understand and extend into a larger full-stack project.

## Next extensions

- Add roster-aware player extraction
- Store author flair and score deltas
- Plot sentiment by week or by team
- Add a FastAPI backend and a richer frontend
- Swap the local store for `pgvector` or a hosted vector database
