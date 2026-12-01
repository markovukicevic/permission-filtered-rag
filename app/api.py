"""Demo HTTP API for permission-filtered contract queries."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.generation import AnswerGenerationError
from app.service import AccessDenied, QueryService


class QueryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_id: str = Field(min_length=1, max_length=100)
    question: str = Field(min_length=1, max_length=1000)
    limit: int = Field(default=3, ge=1, le=3)

    @field_validator("question")
    @classmethod
    def question_must_contain_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("question must not be blank")
        return value


class CitationItem(BaseModel):
    document_id: str


class QueryResponseModel(BaseModel):
    answer: str
    citations: list[CitationItem]
    demo_only: bool


class CitationDocumentResponse(BaseModel):
    document_id: str
    content: str
    demo_only: bool = True


def create_app(service: QueryService | None = None) -> FastAPI:
    query_service = service or QueryService()
    repository = query_service.repository
    api = FastAPI(
        title="Permission-Filtered Contract Demo",
        description="Local demo API using synthetic fixture users and contracts.",
        version="0.1.0",
    )
    # This app deliberately uses synthetic fixture identities, not authentication.
    # A deployment must place a real identity-aware access layer in front of it.
    api.state.demo_only = True
    web_dir = Path(__file__).resolve().parent / "static"

    @api.get("/", include_in_schema=False)
    def web_ui() -> FileResponse:
        return FileResponse(web_dir / "index.html")

    @api.get("/app.css", include_in_schema=False)
    def app_css() -> FileResponse:
        return FileResponse(web_dir / "app.css", media_type="text/css")

    @api.get("/app.js", include_in_schema=False)
    def app_js() -> FileResponse:
        return FileResponse(web_dir / "app.js", media_type="text/javascript")

    @api.exception_handler(AnswerGenerationError)
    async def answer_generation_failed(_request, _exception):
        return JSONResponse(status_code=502, content={"detail": "Answer generation failed"})

    @api.get("/healthz")
    def health() -> dict[str, object]:
        return {"status": "ok", "demo_only": True}

    @api.post("/query", response_model=QueryResponseModel)
    def query(payload: QueryRequest) -> QueryResponseModel:
        try:
            identity = repository.get_identity(payload.user_id)
        except KeyError as exc:
            raise HTTPException(status_code=401, detail="Unknown demo identity") from exc
        response = query_service.ask(identity, payload.question, limit=payload.limit)
        return QueryResponseModel(**response.to_dict())

    @api.get("/citations/{document_id}", response_model=CitationDocumentResponse)
    def open_citation(document_id: str, user_id: str) -> CitationDocumentResponse:
        try:
            identity = repository.get_identity(user_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="Document unavailable") from exc
        try:
            content = query_service.open_citation(identity, document_id)
        except (AccessDenied, KeyError) as exc:
            raise HTTPException(status_code=404, detail="Document unavailable") from exc
        return CitationDocumentResponse(document_id=document_id, content=content)

    return api
