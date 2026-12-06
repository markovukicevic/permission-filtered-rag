# Permission-Filtered RAG

**Same question. Different access.**

Ask a question about a supplier contract and see how document permissions shape the answer. Each result links to the contract text you can read from that demo perspective.

**[Open the live demo](https://rag-demo.markovu.com/)**

## Try it with one question

> What’s the payment term for orders over €10,000?

Run the same question from two perspectives in Company A:

| Demo perspective | What you can find |
| --- | --- |
| Procurement manager | The confidential amendment says payment is due in **45 days** for orders over €10,000. Open citation **A-002** to read the clause. |
| Procurement clerk | The standard contract **A-001** gives a general term of **30 days** and specifies no special term for orders over €10,000. The amendment is outside this role’s access. |

Use the identity selector to switch perspectives and submit the same question again. All companies, accounts, and contracts in the demo are fictional.

## How it works

The app checks company and role permissions before searching contract text. It shows matching passages with citations and checks access again when you open a source.

## For developers

### Setup

From the project root, create a virtual environment and install the app and test dependencies:

```sh
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

### Command-line demo

The local query service applies the tenant and role policy before reading contract text, ranks matching passages with simple lexical search, and returns answers with document citations. Opening a citation checks the current fixture permissions again. Search is not semantic.

The command-line demo selects one of the fixture identities. These identities are for local demonstrations only; they are not authentication credentials.

```sh
./.venv/bin/python -m app.cli \
  --user a-manager \
  --question "What is the payment term for orders over 10000?"
```

Try `a-clerk` with the same question to see the result under a more limited role. The JSON response includes the answer text, document IDs to cite, and a `demo_only` marker.

### Local HTTP API

Start the API on loopback:

```sh
./.venv/bin/python -m app.server
```

The interactive API docs are at `http://127.0.0.1:8000/docs`. `POST /query` takes a demo `user_id`, a question, and an optional retrieval limit. `GET /citations/{document_id}?user_id=...` rechecks fixture permissions before returning source text. The API binds to `127.0.0.1`; its `user_id` selector is not authentication and must not be exposed as a public service.

Example query:

```sh
curl -X POST http://127.0.0.1:8000/query \\
  -H 'Content-Type: application/json' \\
  -d '{"user_id":"a-manager","question":"What is the payment term for orders over 10000?"}'
```

### Optional OpenAI answer generation

Extractive answers remain the default. To use the optional OpenAI Responses API backend, install its extra dependency and set the key and model in your shell or project-root `.env` file:

```sh
./.venv/bin/python -m pip install -r requirements-openai.txt
export OPENAI_API_KEY="your-key"
export OPENAI_MODEL="your-model-id"
./.venv/bin/python -m app.cli \
  --user a-manager \
  --question "What is the payment term for orders over 10000?" \
  --answer-mode openai
```

Alternatively, put `OPENAI_API_KEY=...` and `OPENAI_MODEL=...` in the project-root `.env`. The CLI loads that file only in OpenAI mode. `.env` is ignored by Git; keep its secret values out of chat and commits.

The API receives the question and only the passages retrieved after the local access filter. The request sets `store=False`, constrains citation IDs to retrieved documents, and fails closed if permissions changed during generation. This does not guarantee that a model's wording is factually supported by its citations. Use synthetic fixtures for this demo; the OpenAI mode sends passage text to OpenAI and should only be used with documents approved for that processing.

### Limits before production

The CLI and local API trust the selected fixture user. A deployed application must derive identity from verified authentication, enforce permissions in its retrieval store, and independently authorize citation opens. The lexical matcher and fixture repository are demonstration components; there is no persistent database, document ingestion flow, or semantic index yet.

### Deployment preparation

The repository includes a Docker image and Compose configuration for a synthetic
demo. The app binds to host loopback only; for a private preview, place a
Cloudflare Tunnel and an Access policy in front of it. Follow
[`deploy/cloudflared/README.md`](deploy/cloudflared/README.md) for the setup
sequence and current security boundary. Do not use real contracts or treat the
fixture identity selector as authentication.

Run the project checks with:

```sh
./.venv/bin/python -m pytest -q
```
