# Permission-Filtered RAG

A multi-tenant application for answering questions about supplier contracts using only documents the user is authorized to access.

The sample data describes two companies with different contract terms and document permissions. Everything in `data/fixtures` is synthetic.

## Current demo

The local query service applies the tenant and role policy before reading contract text, ranks matching passages with simple lexical search, and returns answers with document citations. Opening a citation checks the current fixture permissions again. Search is not semantic.

The command-line demo selects one of the fixture identities. These identities are for local demonstrations only; they are not authentication credentials.

```sh
./.venv/bin/python -m app.cli \
  --user a-manager \
  --question "rok placanja za porudzbine preko 10000"
```

Try `a-clerk` with the same question to see the result under a more limited role. The JSON response includes the answer text, document IDs to cite, and a `demo_only` marker.

### Optional OpenAI answer generation

Extractive answers remain the default. To use the optional OpenAI Responses API backend, install its extra dependency and set the key and model in your shell or project-root `.env` file:

```sh
./.venv/bin/python -m pip install -r requirements-openai.txt
export OPENAI_API_KEY="your-key"
export OPENAI_MODEL="your-model-id"
./.venv/bin/python -m app.cli \
  --user a-manager \
  --question "rok placanja za porudzbine preko 10000" \
  --answer-mode openai
```

Alternatively, put `OPENAI_API_KEY=...` and `OPENAI_MODEL=...` in the project-root `.env`. The CLI loads that file only in OpenAI mode. `.env` is ignored by Git; keep its secret values out of chat and commits.

The API receives the question and only the passages retrieved after the local access filter. The request sets `store=False`, constrains citation IDs to retrieved documents, and fails closed if permissions changed during generation. This does not guarantee that a model's wording is factually supported by its citations. Use synthetic fixtures for this demo; the OpenAI mode sends passage text to OpenAI and should only be used with documents approved for that processing.

## Limits before production

The CLI trusts the selected fixture user. A deployed application must derive identity from verified authentication, enforce permissions in its retrieval store, and independently authorize citation opens. The lexical matcher and fixture repository are demonstration components; there is no database, web API, or semantic index yet.

Run the project checks with:

```sh
./.venv/bin/python -m pytest -q
```
