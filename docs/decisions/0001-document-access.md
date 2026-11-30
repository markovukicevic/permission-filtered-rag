# 0001 — Document access policy

## Decision

Access requires both the same tenant and an intersection between the authenticated user's roles and the document's allowed roles. Empty roles or permissions deny access. Test identities and documents are synthetic; they are not authentication credentials.

The backend will derive identity from verified authentication. Retrieval must enforce this policy before document text reaches the generator. Opening a citation must independently check current permission, including after revocation.

## Rationale and consequences

A shared role name across organizations does not grant cross-tenant access. The pure Python policy provides a testable reference for the later database implementation; the SQL query will need independent isolation and revocation tests.

## Verification

Tests compare the full set of accessible document IDs for each demo user, check cross-tenant access, role overlap, and empty permissions. Later stages will test generator input and citation access.
