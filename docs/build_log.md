# Build log

This file records each step in the format the master prompt asks for. The steps were run,
and every claim below was checked with a command. Where a command was not run, the line
says so.

## STEP 0 — Discovery and 160-concept audit
- Delivered: `docs/phase0_audit.md` (all 160 concepts labelled).
- Verified (ran): file exists, 160 rows counted.
- NOT verified: nothing.
- Defects found: none.
- User action: none.
- NEXT STEP: Step 1 — environment.

## STEP 1 — Environment
- Delivered: `.env.example`, `orchestration/aio.py`, `scripts/check_env.py`, `scripts/check_llm.py`.
- Verified (ran): `python -m scripts.check_env`, `python -m scripts.check_llm`.
- NOT verified: model names were checked live with `models.list()` in the first session.
- Defects found: `.env` was not loaded by the API; fixed with `load_dotenv()`.
- User action: put `GROQ_API_KEY` in `.env`.
- NEXT STEP: Step 2 — skeleton.

## STEP 2 — Skeleton, state, schemas, rules
- Delivered: `CLAUDE.md`, `orchestration/state.py`, `api/schemas/request_models.py`,
  `governance/policies/rules.yaml`.
- Verified (ran): `python -c "import api.main"`.
- NOT verified: nothing.
- Defects found: schemas were not strict; fixed with `extra="forbid"`.
- User action: none.
- NEXT STEP: Step 3 — guardrails.

## STEP 3 — Guardrails and PII
- Delivered: `governance/guardrails/safety.py`, `tests/unit/test_guardrails.py`.
- Verified (ran): `python -m pytest tests/unit/test_guardrails.py`.
- NOT verified: no red-team run yet.
- Defects found: output PII was not redacted; fixed with `redact_output()`.
- User action: none.
- NEXT STEP: Step 4 — data and tools.

## STEP 4 — Data and tools
- Delivered: `data/kb.json` (10 English + 10 French sheets), `tools/registry.py`,
  `tools/ingestion_pipeline.py`, `tools/definitions/{rag,sql,webhook,idempotency}_tool.py`,
  `scripts/seed_db.py`, `scripts/check_rag.py`.
- Verified (ran): `python -m scripts.check_rag` → 5/5.
- NOT verified: nothing.
- Defects found: French questions did not match English sheets; fixed with French sheets
  and French stop words.
- User action: none.
- NEXT STEP: Step 5 — prompts, router, agents.

## STEP 5 — Prompts, router, agents
- Delivered: `prompts/library/*` (versioned, XML), `orchestration/router.py`,
  `orchestration/runtime.py`, `agents/tool_loop.py`, `agents/orchestrator/agent.py`,
  `agents/specialists/*/agent.py`.
- Verified (ran): `python -m scripts.check_supervisor`.
- NOT verified: routing accuracy on real traffic.
- Defects found: routing read free text; fixed with a JSON schema and validation.
- User action: none.
- NEXT STEP: Step 6 — graph, checkpointer, HITL.

## STEP 6 — Graph, checkpointer, HITL
- Delivered: `orchestration/graph.py`, `agents/approval.py`, `orchestration/cache.py`,
  `tests/integration/test_graph.py`.
- Verified (ran): `python -m pytest -q` → 22 passed, including the approval and refusal paths.
- NOT verified: approval across two API workers (only one worker is supported).
- Defects found: a refused action was reported as "pending"; fixed with `approval_decided`.
- User action: none.
- NEXT STEP: Step 7 — API, auth, log check.

## STEP 7 — API, auth, log check
- Delivered: `api/main.py`, `api/middleware/auth.py`, `api/middleware/correlation.py`,
  `api/routes/chat.py`, `tests/unit/test_auth.py`.
- Verified (ran): `/health`, `/chat`, `/approve` through Docker; `grep` on logs shows hashed ids.
- NOT verified: load test.
- Defects found: an empty key meant open access; fixed (fail closed with 503).
- User action: set `API_KEY_EMPLOYEE`, `API_KEY_REVIEWER`, `WEBHOOK_SECRET` in `.env`.
- NEXT STEP: Step 8 — evals.

## STEP 8 — Evals
- Delivered: `evals/datasets/golden_dataset.json` (24 cases), `evals/suites/llm_as_judge.py`,
  `evals/reports/`.
- Verified (ran): full run → 24/24 PASS, 0 FAIL, 0 ERROR. P95 132.9 s (free-tier 429 backoff).
- NOT verified: judge agreement with a human labeler.
- Defects found: the "judge" only searched keywords; replaced with a real judge call that
  reports PASS, FAIL, ERROR, P95 latency and cost per request.
- User action: none.
- NEXT STEP: Step 9 — webhooks.

## STEP 9 — Webhooks
- Delivered: `api/routes/webhooks.py`, `tools/definitions/webhook_tool.py`,
  `tools/definitions/idempotency_tool.py`, `tests/unit/test_webhook.py`.
- Verified (ran): `python -m pytest tests/unit/test_webhook.py`; live call with a valid and an
  invalid signature.
- NOT verified: delivery to a real CRM.
- Defects found: the route echoed the body and checked nothing; fixed (HMAC + idempotency).
- User action: keep `WEBHOOK_SECRET` private.
- NEXT STEP: Step 10 — hardened Docker.

## STEP 10 — Hardened Docker
- Delivered: `Dockerfile`, `docker-entrypoint.sh`, `docker-compose.yml`,
  `docker-compose.override.example.yml`, `.dockerignore`.
- Verified (ran): `docker compose up -d --build`, `/health`, `/chat`, `/approve`, `/webhook`.
- NOT verified: a full Docker Desktop cold start on a fresh machine.
- Defects found: read-only root broke SQLite; fixed with a named volume plus seed at startup.
- User action: none.
- NEXT STEP: Step 11 — final docs.

## STEP 11 — Final docs
- Delivered: `README.md`, `docs/architecture.md`, `docs/phase0_audit.md`, this file.
- Verified (ran): `python -m pytest -q`, `python -m scripts.check_rag`, eval suite.
- NOT verified: double-click of `start.bat` from Windows Explorer.
- Defects found: `timeout /t` failed when Git tools were in PATH; replaced with `ping -n`.
- User action: double-click `start.bat`.
- NEXT STEP: none — project complete.
