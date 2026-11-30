"""Permission-filtered contract question service for the local demo."""

from __future__ import annotations

from dataclasses import dataclass

from app.access import Identity, can_access
from app.repository import FixtureRepository
from app.search import Passage, search_passages


class AccessDenied(PermissionError):
    """The current identity is not permitted to open the requested citation."""


@dataclass(frozen=True)
class Citation:
    document_id: str


@dataclass(frozen=True)
class QueryResponse:
    answer: str
    citations: tuple[Citation, ...]
    demo_only: bool = True

    def to_dict(self) -> dict:
        return {
            "answer": self.answer,
            "citations": [{"document_id": item.document_id} for item in self.citations],
            "demo_only": self.demo_only,
        }


def _passages(document_id: str, markdown: str) -> list[Passage]:
    return [
        Passage(document_id, line.strip())
        for line in markdown.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


class QueryService:
    """Search only authorized fixture documents and return source text verbatim."""

    def __init__(self, repository: FixtureRepository | None = None) -> None:
        self.repository = repository or FixtureRepository()

    def ask(self, identity: Identity, question: str, limit: int = 3) -> QueryResponse:
        if not question or not question.strip():
            raise ValueError("question must not be empty")

        # Enforce access before reading any contract text into the retrieval path.
        allowed = [
            document
            for document in self.repository.list_document_access()
            if can_access(identity, document)
        ]
        passages: list[Passage] = []
        for document in allowed:
            passages.extend(_passages(document.document_id, self.repository.read_document(document.document_id)))

        hits = search_passages(question, passages, limit=limit)
        if not hits:
            return QueryResponse("No matching passage was found in your accessible contracts.", ())

        # This MVP is extractive: it returns source passages, not model-generated claims.
        answer = "\n".join(hit.text for hit in hits)
        citations = tuple(Citation(document_id) for document_id in dict.fromkeys(hit.document_id for hit in hits))
        return QueryResponse(answer, citations)

    def open_citation(self, identity: Identity, document_id: str) -> str:
        # Fetch current policy on every open, so a revoked permission takes effect.
        document = next(
            (item for item in self.repository.list_document_access() if item.document_id == document_id),
            None,
        )
        if document is None or not can_access(identity, document):
            raise AccessDenied("Document is unavailable")
        return self.repository.read_document(document_id)
