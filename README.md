# Permission-Filtered RAG

A multi-tenant application for answering questions about supplier contracts using only documents the user is authorized to access.

The sample data describes two companies with different contract terms and document permissions. Everything in `data/fixtures` is synthetic.

## Current demo

The local query service applies the tenant and role policy before reading contract text, ranks matching passages with simple lexical search, and returns the source wording with document citations. Opening a citation checks the current fixture permissions again. Search is not semantic, and answers are extractive: the service does not call an AI model or generate new claims.

The command-line demo selects one of the fixture identities. These identities are for local demonstrations only; they are not authentication credentials.

```sh
./.venv/bin/python -m app.cli \
  --user a-manager \
  --question "rok placanja za porudzbine preko 10000"
```

Try `a-clerk` with the same question to see the result under a more limited role. The JSON response includes the answer text, document IDs to cite, and a `demo_only` marker.

## Limits before production

The CLI trusts the selected fixture user. A deployed application must derive identity from verified authentication, enforce permissions in its retrieval store, and independently authorize citation opens. The lexical matcher and fixture repository are demonstration components; there is no database, web API, semantic index, or LLM integration yet.

Run the project checks with:

```sh
./.venv/bin/python -m pytest -q
```
