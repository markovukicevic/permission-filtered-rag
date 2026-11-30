"""Document-level access policy for authenticated identities."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Identity:
    user_id: str
    tenant_id: str
    roles: frozenset[str]


@dataclass(frozen=True)
class DocumentAccess:
    document_id: str
    tenant_id: str
    allowed_roles: frozenset[str]


def can_access(identity: Identity, document: DocumentAccess) -> bool:
    """Require a matching tenant and at least one explicitly permitted role."""
    return identity.tenant_id == document.tenant_id and bool(
        identity.roles & document.allowed_roles
    )


def accessible_document_ids(
    identity: Identity, documents: list[DocumentAccess]
) -> set[str]:
    return {document.document_id for document in documents if can_access(identity, document)}
