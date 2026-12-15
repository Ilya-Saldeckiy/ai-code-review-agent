# AI Code Review Agent

Portfolio MVP for asynchronous multi-agent code review. Three independent role prompts run concurrently through LiteLLM. Pydantic validates outputs; invalid outputs are reported as failed agents. Human approval is required; the service never merges or executes submitted code.

## Architecture
FastAPI → RabbitMQ → worker → concurrent code/security/test reviewers → PostgreSQL → result API.

## Run locally
Copy `.env.example` to `.env`, change local secrets consistently (including URLs), configure your LLM provider key, then run `docker compose up --build`.

Submit a sanitized diff:
```sh
curl -X POST http://localhost:8000/reviews -H 'X-API-Key: YOUR_KEY' -H 'Content-Type: application/json' -d '{"diff":"diff --git a/example.py b/example.py"}'
```
Poll `GET /reviews/<id>` using the same API key. A 404 means no stored result yet. Check `failed_agents` even when the response is successful.

## Tests
`python -m pip install -r requirements.txt && python -m pytest -q`

## Scope and limitations
This is an initial MVP, not production-ready. Direct diff submission only. The three roles are independent LLM calls, not autonomous tool-enabled agents. AGENTS.md and SKILL.md document development conventions; runtime prompts do not load these files. GitHub/GitLab webhooks and PR comments, MCP, RAG/pgvector, retries/dead-letter queues, robust job states, tenant isolation, secret scanning and integration tests are roadmap items. Only submit code you are authorized to send to the configured model provider. Use local-only networking for development. Dependencies are not yet locked.

