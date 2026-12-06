"""Demo HTTP API for permission-filtered contract queries."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.demo_limits import DemoLimits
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
    limits = DemoLimits()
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

    def client_address(request: Request) -> str:
        # Uvicorn resolves forwarded addresses only from configured trusted peers.
        return request.client.host if request.client else "unknown"

    @api.get("/demo/quota")
    def query_quota(request: Request, response: Response) -> dict[str, int]:
        response.headers["Cache-Control"] = "no-store"
        quota = limits.quota(client_address(request))
        return {"remaining": quota.remaining, "reset_in": quota.reset_in}

    @api.post("/query", response_model=QueryResponseModel)
    def query(payload: QueryRequest, request: Request, response: Response) -> QueryResponseModel:
        if not limits.search_slots.acquire(blocking=False):
            raise HTTPException(
                status_code=503, detail="The demo is busy. Try again shortly.",
                headers={"Retry-After": "2", "Cache-Control": "no-store"},
            )
        try:
            quota = limits.quota(client_address(request), consume=True)
            headers = {
                "Cache-Control": "no-store",
                "X-Demo-Queries-Remaining": str(max(0, quota.remaining - 1)),
                "X-Demo-Reset-In": str(quota.reset_in),
            }
            if not quota.remaining:
                raise HTTPException(
                    status_code=429, detail="Demo search limit reached.",
                    headers={**headers, "Retry-After": str(quota.reset_in)},
                )
            try:
                identity = repository.get_identity(payload.user_id)
            except KeyError as exc:
                raise HTTPException(
                    status_code=401, detail="Unknown demo identity", headers=headers,
                ) from exc
            result = query_service.ask(identity, payload.question, limit=payload.limit)
            response.headers.update(headers)
            return QueryResponseModel(**result.to_dict())
        finally:
            limits.search_slots.release()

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
