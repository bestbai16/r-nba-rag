from __future__ import annotations

import hashlib
import math
import re
from collections import Counter

from openai import OpenAI

from rnba_rag.models import SearchFilters, SearchResult

POSITIVE_WORDS = {
    "amazing",
    "awesome",
    "best",
    "great",
    "hope",
    "improved",
    "love",
    "monster",
    "strong",
}
NEGATIVE_WORDS = {
    "awful",
    "bad",
    "concern",
    "hate",
    "lost",
    "rough",
    "scared",
    "terrible",
    "worried",
}


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z']{2,}", text.lower())


class HybridRAGClient:
    def __init__(self, openai_api_key: str | None, embedding_model: str, summary_model: str) -> None:
        self.openai_api_key = openai_api_key
        self.embedding_model = embedding_model
        self.summary_model = summary_model
        self._client = OpenAI(api_key=openai_api_key) if openai_api_key else None
        self.last_error: str | None = None

    @property
    def using_openai(self) -> bool:
        return self._client is not None

    @property
    def embedding_backend(self) -> str:
        if self.using_openai:
            return f"openai:{self.embedding_model}"
        return "local:hashing-v1"

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if self._client is not None:
            try:
                response = self._client.embeddings.create(
                    model=self.embedding_model,
                    input=texts,
                )
                self.last_error = None
                return [item.embedding for item in response.data]
            except Exception as exc:
                self._disable_openai(exc, operation="embedding")
        return [self._hashed_embedding(text) for text in texts]

    def summarize(
        self,
        question: str,
        filters: SearchFilters,
        results: list[SearchResult],
    ) -> str:
        if not results:
            return "No matching evidence was found for the current query and filters."
        if self._client is None:
            return self._fallback_summary(question=question, filters=filters, results=results)

        context = []
        for index, result in enumerate(results, start=1):
            context.append(
                "\n".join(
                    [
                        f"[{index}] {result.title}",
                        f"date={result.created_date} | season={result.season or 'unknown'}",
                        f"teams={', '.join(result.team_tags) or 'none'}",
                        f"players={', '.join(result.player_tags) or 'none'}",
                        result.text,
                    ]
                )
            )

        prompt = "\n\n".join(
            [
                "You analyze Reddit fan sentiment from r/nba.",
                "Answer only from the retrieved evidence. If the evidence is mixed, say so clearly.",
                f"Question: {question}",
                f"Active filters: {filters.description()}",
                "Retrieved evidence:",
                "\n\n".join(context),
                "Write a concise markdown summary with these sections:",
                "1. Overall sentiment",
                "2. Main narratives",
                "3. Disagreements or nuance",
                "4. Evidence highlights",
                "5. Caveats",
            ]
        )

        try:
            response = self._client.responses.create(
                model=self.summary_model,
                input=prompt,
                max_output_tokens=700,
            )
            self.last_error = None
            return response.output_text
        except Exception as exc:
            self._disable_openai(exc, operation="summary")
            return self._fallback_summary(question=question, filters=filters, results=results)

    def _fallback_summary(
        self,
        question: str,
        filters: SearchFilters,
        results: list[SearchResult],
    ) -> str:
        score = 0
        token_counts = Counter()
        for result in results:
            tokens = _tokenize(result.text)
            token_counts.update(tokens)
            score += sum(1 for token in tokens if token in POSITIVE_WORDS)
            score -= sum(1 for token in tokens if token in NEGATIVE_WORDS)

        if score > 2:
            tone = "mostly positive"
        elif score < -2:
            tone = "mostly negative"
        else:
            tone = "mixed"

        highlights = []
        for result in results[:3]:
            excerpt = result.text.splitlines()[-1][:220].strip()
            highlights.append(f"- `{result.created_date}`: {excerpt}")

        common_terms = [
            token
            for token, _count in token_counts.most_common(12)
            if token not in {"thread", "title", "comment", "post", "body"}
        ][:5]

        return "\n".join(
            [
                self._fallback_reason(),
                "",
                f"Question: {question}",
                f"Filters: {filters.description()}",
                "",
                f"Overall tone looks **{tone}** across the retrieved discussion.",
                "",
                "Likely themes:",
                f"- Frequent terms: {', '.join(common_terms) or 'No dominant terms found'}",
                f"- Retrieved {len(results)} evidence chunks from the local index",
                "",
                "Evidence highlights:",
                *highlights,
                "",
                "Caveat: add `OPENAI_API_KEY` and re-index or query with the OpenAI backend for a full grounded summary.",
            ]
        )

    def _disable_openai(self, exc: Exception, operation: str) -> None:
        self.last_error = f"{operation} failed with {exc.__class__.__name__}: {self._clean_error_message(exc)}"
        self._client = None

    def _fallback_reason(self) -> str:
        if self.last_error:
            return (
                f"OpenAI {self.last_error}, so this is a retrieval-only digest "
                "rather than a model-generated synthesis."
            )
        return "`OPENAI_API_KEY` is not set, so this is a retrieval-only digest rather than a model-generated synthesis."

    @staticmethod
    def _clean_error_message(exc: Exception) -> str:
        message = " ".join(str(exc).split())
        lowered = message.lower()
        error_type = exc.__class__.__name__
        if not message:
            return "unknown error"
        if error_type == "RateLimitError" and ("insufficient_quota" in lowered or "quota" in lowered):
            return "insufficient quota on the configured OpenAI account"
        if error_type == "APIConnectionError" or "connection error" in lowered:
            return "connection error reaching OpenAI"
        if error_type == "AuthenticationError" or "invalid api key" in lowered:
            return "authentication failed for the configured OpenAI key"
        return message[:120]

    def _hashed_embedding(self, text: str, dimensions: int = 256) -> list[float]:
        vector = [0.0] * dimensions
        for token in _tokenize(text):
            digest = hashlib.md5(token.encode("utf-8")).hexdigest()
            index = int(digest[:8], 16) % dimensions
            sign = 1.0 if int(digest[8:10], 16) % 2 == 0 else -1.0
            vector[index] += sign

        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]
