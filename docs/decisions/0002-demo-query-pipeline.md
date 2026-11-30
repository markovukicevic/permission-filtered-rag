# 0002 — Local demo query pipeline

## Decision

The next slice is a dependency-free local query service over the synthetic fixtures. It filters document metadata through the existing tenant-and-role policy before reading contract files, ranks only those authorized passages with lexical term overlap, and returns matching source wording with document IDs. Citation opens look up current fixture policy again before returning file text.

The CLI selects a fixture identity and marks responses as demo-only. It is not an authentication boundary. The answer is extractive and does not call a language model.

## Rationale and consequences

This provides a runnable, testable end-to-end path without adding a database, external service, paid model call, or new runtime dependency. Search is deterministic but does not understand meaning or resolve conflicting clauses. A future generator must receive only authorized retrieved passages, and the deployed application must use verified identity and enforce permissions in its storage and citation paths.

## Verification

Tests cover private-document exclusion before file reads, tenant isolation, ASCII and diacritic-insensitive terms, grouped numeric terms, citation access after revocation, and denied or unknown citations. The local fixtures and identities remain synthetic.
