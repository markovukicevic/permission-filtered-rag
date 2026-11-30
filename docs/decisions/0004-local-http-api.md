# 0004 — Loopback-only HTTP API

## Decision

Add a small FastAPI surface for health, query, and citation-open operations. The server binds to `127.0.0.1` only. Query and citation requests select synthetic fixture identities; no authentication mechanism is provided. Requests are validated, inaccessible citations are returned as 404, and provider errors return a generic 502 response.

## Rationale and consequences

The HTTP surface makes the local demo usable by API clients while keeping its trust boundary visible. The fixture `user_id` field is not an identity proof, so the server is for local demonstration only and must not be published or exposed through a proxy. A deployed version needs a verified authentication integration and a persistent permission-aware store.

## Verification

FastAPI `TestClient` checks health, query results, tenant and role isolation, citation opens, missing and unauthorized documents, validation errors, unknown identities, and sanitized answer-generation failures.
