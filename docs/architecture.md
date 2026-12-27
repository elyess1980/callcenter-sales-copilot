# Architecture — CallCenter Sales Copilot

## 13 layers

| Layer | Implementation | Status |
|---|---|---|
| 1. API | FastAPI `/health`, `/chat`, `/approve`, `/webhook`; correlation id middleware | done |
| 2. Auth | Separate employee and reviewer keys, constant-time compare, fail closed (503) | done |
| 3. Schemas | Pydantic v2, `extra="forbid"`, length limits | done |
| 4. Guardrails | Input (NFKC, injection, length), retrieval (snippets as data), tool (allow-list, budget), output (PII redaction, `tidy_answer`), HITL (interrupt + re-check) | done |
| 5. Orchestration | LangGraph `StateGraph`, iteration cap 6, error note in the result | done |
| 6. Supervisor | JSON schema routing with `intent`, `next_agent`, `reason`; whitelist validation | done |
| 7. Specialists | `agents/specialists/<name>_agent/agent.py`, isolated, own prompt | done |
| 8. Tools | Registry, allow-list per agent, parameterized SQL, sandbox refuses on Windows | done |
| 9. Prompts | `prompts/library/`, XML-wrapped, version constants | done |
| 10. Persistence | `MemorySaver` checkpoints (dev); SQLite for customer data and idempotency keys | partial: in-memory checkpoints |
| 11. Cache | `TTLCache` 256 entries / 15 min, read-only answers only | done |
| 12. Automation | HMAC-SHA256 signed tickets; incoming webhook signature + idempotency key | done |
| 13. Observability | structlog JSON, correlation id, hashed user id, PII redaction filter; real LLM judge | done |

## HITL flow

1. `POST /chat` → supervisor routes to `followup` → the agent writes a draft.
2. The graph stops before `approval_gate` (`interrupt_before`). The answer has
   `status: "pending_approval"` and a `thread_id`.
3. A reviewer calls `POST /approve` with `X-API-Key: <reviewer key>` and
   `{"thread_id": "...", "approved": true|false}`.
4. `execute_action` re-checks `approved` in code. If false, nothing is signed.
   If true, a signed ticket is built with `WEBHOOK_SECRET`.

## Verified live

- `python -m pytest -q` → 22 passed.
- `python -m scripts.check_rag` → 5/5.
- `python -m scripts.check_supervisor` → structured decision.
- Eval suite with the real judge → 24/24 PASS, report in `evals/reports/`.
  P95 was 132.9 s on the free tier because of 429 backoff, not model speed.
- Docker: `/health`, `/chat` (French and English), `/approve`, `/webhook`.

## NOT verified live

- Approval across two API workers: `MemorySaver` is per process, so run one worker.
- Delivery to a real CRM (no CRM connected).
- Double-click of `start.bat` from Windows Explorer.
- Judge agreement with a human labeler.

## Deviations from the master prompt, and why

- **SQLite instead of Postgres + pgvector.** No paid host, 8 GB RAM, one user. BM25 over
  20 short sheets is enough. Trigger to move: recall below 90 % or more than 500 documents.
- **No Redis.** The cache is in-process. Trigger: more than one worker.
- **`MemorySaver` instead of `AsyncPostgresSaver`.** No Postgres. A restart clears pending
  approvals, so a reviewer must approve before a restart. Trigger: real traffic.
- **No MCP servers, no JWT, no Kubernetes.** Not needed for one team on one machine.
- **French answers, not Arabic.** The buyer writes French; the prompt template said Arabic.

## Limits to keep in mind

- Pending approvals live in memory. Restarting the container drops them.
- The API runs one worker; a second worker would not see the first worker's threads.
- PII is masked before a model call, but the answer is only regex-checked, not audited.

## Rollback

1. `docker images` and find the previous `callcenter-sales-copilot-app` id.
2. `docker tag <old-id> callcenter-sales-copilot-app:latest` then `docker compose up -d`.
3. Or restore the previous `data/kb.json` and prompts from a backup and rebuild.

Model names and prompt versions are in `.env` and `prompts/library/`, so a rollback is a
one-line change.
