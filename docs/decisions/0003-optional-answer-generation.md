# 0003 — Optional model answer generation

## Decision

Keep the extractive answer mode as the default and add an opt-in OpenAI Responses API generator. The generator receives the user question and only passages selected after tenant and role filtering. Its structured output can cite only retrieved document IDs. The service rechecks permissions after generation and suppresses the answer if any retrieved document became inaccessible while the request was in flight.

The OpenAI SDK is an optional dependency. The API key and model ID come from environment configuration. Requests set `store=False`; no API request is made by local tests.

## Rationale and consequences

This adds a genuine answer-synthesis option while leaving the zero-cost, offline extractive path as the default. The model can still produce wording that its citations do not fully support; citation-ID validation does not prove factual faithfulness. The CLI uses synthetic identities and is not production authentication. API mode sends the selected passages to OpenAI, so real documents require an approved data-processing decision.

## Verification

Fake-client tests check the request contains only supplied passages, response storage is disabled, citation IDs are restricted to retrieved documents, unsupported citations fail, and incomplete responses are rejected. Service tests check generator input is permission-filtered and generated text is discarded if access changes during the model call.
