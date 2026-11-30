"""Read the synthetic fixture identities, access rules, and contract files."""

from __future__ import annotations

import json
import re
from pathlib import Path

from app.access import DocumentAccess, Identity


class FixtureDataError(ValueError):
    """Raised when the local demo fixture data is malformed or incomplete."""


class FixtureRepository:
    """A small file-backed repository for the synthetic application demo.

    Access metadata is read again for every operation so citation opens observe
    permission changes made after a query was answered.
    """

    def __init__(self, fixture_dir: Path | None = None) -> None:
        self.fixture_dir = fixture_dir or Path(__file__).resolve().parents[1] / "data" / "fixtures"
        self.contract_dir = self.fixture_dir / "contracts"

    def _read_catalog(self) -> dict:
        try:
            return json.loads((self.fixture_dir / "access.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise FixtureDataError("Could not read fixture access.json") from exc

    def get_identity(self, user_id: str) -> Identity:
        catalog = self._read_catalog()
        for user in catalog.get("users", []):
            if user.get("user_id") == user_id:
                return Identity(
                    user_id=user["user_id"],
                    tenant_id=user["tenant_id"],
                    roles=frozenset(user["roles"]),
                )
        raise KeyError(f"Unknown demo user: {user_id}")

    def list_document_access(self) -> list[DocumentAccess]:
        catalog = self._read_catalog()
        try:
            documents = [
                DocumentAccess(
                    document_id=document["document_id"],
                    tenant_id=document["tenant_id"],
                    allowed_roles=frozenset(document["allowed_roles"]),
                )
                for document in catalog["documents"]
            ]
        except (KeyError, TypeError) as exc:
            raise FixtureDataError("Malformed document access entry") from exc
        ids = [document.document_id for document in documents]
        if len(ids) != len(set(ids)):
            raise FixtureDataError("Duplicate document IDs in fixture access data")
        return documents

    def read_document(self, document_id: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", document_id):
            raise KeyError(f"Unknown document: {document_id}")
        path = (self.contract_dir / f"{document_id}.md").resolve()
        if path.parent != self.contract_dir.resolve() or not path.is_file():
            raise KeyError(f"Unknown document: {document_id}")
        try:
            return path.read_text(encoding="utf-8")
        except OSError as exc:
            raise FixtureDataError(f"Could not read contract {document_id}") from exc
