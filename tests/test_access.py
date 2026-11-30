import json
from pathlib import Path

import pytest

from app.access import DocumentAccess, Identity, accessible_document_ids, can_access


FIXTURES = Path(__file__).resolve().parents[1] / "data" / "fixtures"


@pytest.fixture
def access_data():
    data = json.loads((FIXTURES / "access.json").read_text(encoding="utf-8"))
    users = {
        user["user_id"]: Identity(user["user_id"], user["tenant_id"], frozenset(user["roles"]))
        for user in data["users"]
    }
    documents = [
        DocumentAccess(doc["document_id"], doc["tenant_id"], frozenset(doc["allowed_roles"]))
        for doc in data["documents"]
    ]
    return users, documents


@pytest.mark.parametrize(
    ("user_id", "expected"),
    [
        ("a-clerk", {"A-001"}),
        ("a-manager", {"A-001", "A-002"}),
        ("b-clerk", {"B-001"}),
        ("a-no-access", set()),
    ],
)
def test_demo_access_sets(access_data, user_id, expected):
    users, documents = access_data
    assert accessible_document_ids(users[user_id], documents) == expected


def test_matching_role_does_not_cross_tenant_boundary(access_data):
    users, documents = access_data
    other_company_document = next(doc for doc in documents if doc.document_id == "B-001")
    assert not can_access(users["a-clerk"], other_company_document)


def test_any_matching_role_grants_access():
    user = Identity("user", "a", frozenset({"finance", "manager"}))
    document = DocumentAccess("doc", "a", frozenset({"manager"}))
    assert can_access(user, document)


@pytest.mark.parametrize(("roles", "allowed"), [(set(), {"manager"}), ({"manager"}, set())])
def test_missing_roles_or_permissions_deny_access(roles, allowed):
    user = Identity("user", "a", frozenset(roles))
    document = DocumentAccess("doc", "a", frozenset(allowed))
    assert not can_access(user, document)


def test_each_fixture_document_has_a_contract(access_data):
    _, documents = access_data
    assert {path.stem for path in (FIXTURES / "contracts").glob("*.md")} == {
        doc.document_id for doc in documents
    }
