import json
import shutil
from pathlib import Path

import pytest

from app.repository import FixtureRepository
from app.service import AccessDenied, QueryService


FIXTURES = Path(__file__).resolve().parents[1] / "data" / "fixtures"


@pytest.fixture
def repository():
    return FixtureRepository(FIXTURES)


def test_manager_gets_matching_private_contract_passage(repository):
    identity = repository.get_identity("a-manager")

    response = QueryService(repository).ask(identity, "rok placanja za porudzbine preko 10000")

    assert "45 dana" in response.answer
    assert response.citations[0].document_id == "A-002"
    assert all(citation.document_id != "B-001" for citation in response.citations)


def test_clerk_search_never_reads_manager_only_contract(repository, monkeypatch):
    identity = repository.get_identity("a-clerk")
    read_ids = []
    original_read = repository.read_document

    def track_read(document_id):
        read_ids.append(document_id)
        return original_read(document_id)

    monkeypatch.setattr(repository, "read_document", track_read)
    response = QueryService(repository).ask(identity, "rok placanja preko 10000")

    assert read_ids == ["A-001"]
    assert all(citation.document_id != "A-002" for citation in response.citations)
    assert "45 dana" not in response.answer


def test_query_is_tenant_scoped_even_when_roles_match(repository):
    identity = repository.get_identity("a-manager")

    response = QueryService(repository).ask(identity, "ukljucujuci porudzbine preko 10000 rok placanja")

    assert "60 dana" not in response.answer
    assert all(citation.document_id != "B-001" for citation in response.citations)


def test_open_citation_rechecks_current_access_after_revocation(tmp_path):
    fixture_dir = tmp_path / "fixtures"
    shutil.copytree(FIXTURES, fixture_dir)
    repository = FixtureRepository(fixture_dir)
    identity = repository.get_identity("a-manager")
    service = QueryService(repository)

    assert "45 dana" in service.open_citation(identity, "A-002")

    access_path = fixture_dir / "access.json"
    access_data = json.loads(access_path.read_text(encoding="utf-8"))
    next(doc for doc in access_data["documents"] if doc["document_id"] == "A-002")["allowed_roles"] = []
    access_path.write_text(json.dumps(access_data), encoding="utf-8")

    with pytest.raises(AccessDenied):
        service.open_citation(identity, "A-002")


@pytest.mark.parametrize("question", ["", "   "])
def test_empty_question_is_rejected(repository, question):
    identity = repository.get_identity("a-clerk")
    with pytest.raises(ValueError, match="question must not be empty"):
        QueryService(repository).ask(identity, question)


def test_unknown_citation_is_denied(repository):
    identity = repository.get_identity("a-manager")
    with pytest.raises(AccessDenied):
        QueryService(repository).open_citation(identity, "not-a-document")
