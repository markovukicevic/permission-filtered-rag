import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.generation import AnswerGenerationError
from app.repository import FixtureRepository
from app.service import QueryService


@pytest.fixture
def client():
    return TestClient(create_app())


def test_health_marks_api_as_demo_only(client):
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "demo_only": True}


def test_query_endpoint_returns_answer_and_citations_for_manager(client):
    response = client.post(
        "/query",
        json={
            "user_id": "a-manager",
            "question": "What is the payment term for orders over 10000?",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["demo_only"] is True
    assert "45 days" in payload["answer"]
    assert {item["document_id"] for item in payload["citations"]} == {"A-001", "A-002"}


def test_query_endpoint_does_not_expose_other_roles_or_tenants(client):
    response = client.post(
        "/query",
        json={
            "user_id": "a-clerk",
            "question": "What is the payment term for orders over 10000?",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert "45 days" not in payload["answer"]
    assert all(item["document_id"] == "A-001" for item in payload["citations"])


def test_citation_endpoint_rechecks_access(client):
    response = client.get("/citations/A-002", params={"user_id": "a-manager"})

    assert response.status_code == 200
    assert "45 days" in response.json()["content"]
    assert response.json()["demo_only"] is True


def test_citation_endpoint_hides_missing_and_unauthorized_documents(client):
    unauthorized = client.get("/citations/A-002", params={"user_id": "a-clerk"})
    missing = client.get("/citations/unknown", params={"user_id": "a-clerk"})
    cross_tenant = client.get("/citations/B-001", params={"user_id": "a-manager"})

    assert unauthorized.status_code == missing.status_code == cross_tenant.status_code == 404
    assert unauthorized.json() == missing.json() == cross_tenant.json()


def test_unknown_demo_user_cannot_query(client):
    response = client.post("/query", json={"user_id": "unknown", "question": "payment terms?"})

    assert response.status_code == 401
    assert response.json() == {"detail": "Unknown demo identity"}


@pytest.mark.parametrize(
    "payload",
    [
        {"user_id": "a-clerk", "question": "   "},
        {"user_id": "a-clerk", "question": "payment?", "limit": 0},
        {"user_id": "a-clerk", "question": "payment?", "extra": "rejected"},
    ],
)
def test_query_endpoint_validates_input(client, payload):
    assert client.post("/query", json=payload).status_code == 422


def test_answer_generator_errors_do_not_leak_exception_details():
    class BrokenGenerator:
        def generate(self, question, passages):
            raise AnswerGenerationError("private provider response detail")

    repo = FixtureRepository()
    client = TestClient(create_app(QueryService(repo, BrokenGenerator())))
    response = client.post("/query", json={"user_id": "a-clerk", "question": "payment term"})

    assert response.status_code == 502
    assert response.json() == {"detail": "Answer generation failed"}
    assert "private provider" not in response.text
