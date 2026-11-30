"""Simple lexical retrieval over passages already filtered by access policy."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class Passage:
    document_id: str
    text: str


@dataclass(frozen=True)
class SearchHit:
    document_id: str
    text: str
    score: int


def _tokens(text: str) -> list[str]:
    folded = text.casefold().replace("đ", "dj")
    normalized = "".join(
        character
        for character in unicodedata.normalize("NFKD", folded)
        if unicodedata.category(character) != "Mn"
    )
    raw_tokens = re.findall(r"\d(?:[\d.,]*\d)?|[^\W\d_]+", normalized, flags=re.UNICODE)
    return [re.sub(r"\D", "", token).lstrip("0") or "0" if token[0].isdigit() else token for token in raw_tokens]


def search_passages(query: str, passages: list[Passage], limit: int = 3) -> list[SearchHit]:
    """Rank passages by query-term overlap; this is demo search, not semantic search."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    query_terms = set(_tokens(query))
    if not query_terms:
        return []

    hits: list[SearchHit] = []
    for passage in passages:
        passage_terms = _tokens(passage.text)
        score = sum(passage_terms.count(term) for term in query_terms)
        if score:
            hits.append(SearchHit(passage.document_id, passage.text, score))
    if not hits:
        return []
    best_score = max(hit.score for hit in hits)
    minimum_score = max(1, (best_score + 1) // 2)
    relevant = [hit for hit in hits if hit.score >= minimum_score]
    return sorted(relevant, key=lambda hit: (-hit.score, hit.document_id, hit.text))[:limit]
