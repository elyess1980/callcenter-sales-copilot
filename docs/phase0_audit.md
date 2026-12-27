# Phase 0 — Audit of the 160 concepts

Project: CallCenter Sales Copilot. Goal: answer sales questions, look up a customer record,
draft a follow-up email or CRM note. Every write action needs a human approval.

Labels: **BUILD** = in v1, **LATER** = only after a measured bottleneck, **SKIP** = not
applicable, **LEARN** = background only.

Condition checks for this project: custom documents = yes (10 English + 10 French sheets),
multi-step tools = yes, server = yes, deployment = Docker on one Windows machine, paid
services = no.

## 1. LLM (20)

| # | Concept | Label | Reason |
|---|---|---|---|
| 1 | Tokenization | LEARN | Managed by the Groq API. |
| 2 | Transformer Architecture | LEARN | Background. |
| 3 | Self-Attention | LEARN | Background. |
| 4 | Context Windows | BUILD | Query max 2000 chars; results capped at 3 snippets. |
| 5 | KV Cache | SKIP | Provider side. |
| 6 | Temperature and Top-p | BUILD | 0.2 for answers, 0.0 for routing. |
| 7 | System Prompts | BUILD | `prompts/library/`, versioned, XML-wrapped. |
| 8 | Few-shot Prompting | LATER | Add only if routing accuracy drops. |
| 9 | Chain of Thought | SKIP | Slower and not needed for routing. |
| 10 | Reasoning Models | LATER | Trial if answers lack depth. |
| 11 | Structured Outputs | BUILD | JSON schema for the supervisor and the judge. |
| 12 | Prompt Caching | SKIP | Not offered on the free tier. |
| 13 | Token Pricing | BUILD | Tracked in the eval report. |
| 14 | Hallucinations | BUILD | Answer from snippets only + "I do not have the information". |
| 15 | Multimodal Inputs | SKIP | Text only. |
| 16 | Fine-tuning with LoRA | SKIP | No data and no budget. |
| 17 | QLoRA | SKIP | Same. |
| 18 | Quantization | SKIP | Hosted API. |
| 19 | Distillation | SKIP | Not needed. |
| 20 | Open vs Closed Models | BUILD | Open-weight `gpt-oss` models on Groq, free tier. |

## 2. RAG (20)

| # | Concept | Label | Reason |
|---|---|---|---|
| 21 | Embeddings | LATER | BM25 is enough for 20 short sheets; trigger: recall < 90 % on the golden set. |
| 22 | Cosine Similarity | LATER | Comes with embeddings. |
| 23 | Chunking Strategies | BUILD | One sheet = one chunk, so no split needed. |
| 24 | Vector Databases | LATER | Trigger: more than 500 documents. |
| 25 | pgvector | LATER | Needs Postgres; no paid host. |
| 26 | HNSW Indexes | LATER | Follows pgvector. |
| 27 | Metadata Filtering | LATER | Trigger: more than one language per audience. |
| 28 | BM25 Keyword Search | BUILD | `tools/definitions/rag_tool.py`, prefix matching, stop words. |
| 29 | Hybrid Search | LATER | Trigger: recall < 90 %. |
| 30 | Reranking | LATER | Costly on 8 GB. |
| 31 | Query Rewriting | LATER | Trigger: routing errors on short questions. |
| 32 | HyDE | SKIP | Extra call for little gain. |
| 33 | Contextual Retrieval | SKIP | Sheets are already self-contained. |
| 34 | Parent-Child Chunking | SKIP | No long documents. |
| 35 | Document Parsing | BUILD | JSON sheets loaded by `tools/ingestion_pipeline.py`. |
| 36 | Citations | BUILD | Source name shown in answers. |
| 37 | GraphRAG | SKIP | Not applicable. |
| 38 | Agentic RAG | SKIP | One search is enough. |
| 39 | Recall@k | BUILD | Checked by `scripts/check_rag.py`. |
| 40 | MRR and nDCG | LATER | Trigger: a second retrieval strategy to compare. |

## 3. AI Agents (20)

| # | Concept | Label | Reason |
|---|---|---|---|
| 41 | Tool Calling | BUILD | Registry + allow-list in `agents/tool_loop.py`. |
| 42 | The Agent Loop | BUILD | Supervisor loop, max 6 iterations. |
| 43 | ReAct Pattern | SKIP | Routing plus a tool call is enough. |
| 44 | Planning | SKIP | Single-shot answers. |
| 45 | Reflection | LATER | Trigger: judge score < 4 on average. |
| 46 | Short-term Memory | BUILD | Graph state per thread. |
| 47 | Long-term Memory | LATER | Needs a persistent store. |
| 48 | MCP Servers | SKIP | No external client to serve. |
| 49 | MCP Clients | SKIP | No MCP tool needed. |
| 50 | Agent Skills | SKIP | Not applicable. |
| 51 | Multi-agent Handoffs | BUILD | Supervisor to specialist, then back. |
| 52 | Orchestrator-Worker Pattern | BUILD | Supervisor = orchestrator, 3 specialists = workers. |
| 53 | LangGraph | BUILD | `orchestration/graph.py`. |
| 54 | OpenAI Agents SDK | SKIP | LangGraph is already in use. |
| 55 | State and Checkpoints | BUILD | `MemorySaver`, per-thread checkpoints. |
| 56 | Human in the Loop | BUILD | `interrupt_before=["approval_gate"]` + `POST /approve`. |
| 57 | Context Engineering | BUILD | Only 3 snippets and the routed query reach the model. |
| 58 | Context Compaction | SKIP | Short contexts. |
| 59 | Stop Conditions | BUILD | Iteration limit 6, tool budget 2. |
| 60 | A2A Protocol | SKIP | Single process. |

## 4. AI System Design (20)

| # | Concept | Label | Reason |
|---|---|---|---|
| 61 | Model Routing | BUILD | Primary `gpt-oss-120b`, judge on `gpt-oss-20b`. |
| 62 | Model Fallbacks | BUILD | Fallback model on any primary failure. |
| 63 | Semantic Caching | SKIP | Exact-match cache is enough. |
| 64 | Prefix Caching | SKIP | Provider side. |
| 65 | Token Budgets | BUILD | Query cap, 3 snippets, short answers. |
| 66 | Streaming Responses | LATER | Trigger: first-token latency above 2 s. |
| 67 | Time to First Token | LATER | Measured only after streaming exists. |
| 68 | Throughput vs Latency | LEARN | One user at a time. |
| 69 | Inference Serving with vLLM | SKIP | Hosted API. |
| 70 | Continuous Batching | SKIP | Provider side. |
| 71 | PagedAttention | SKIP | Provider side. |
| 72 | Speculative Decoding | SKIP | Provider side. |
| 73 | GPU vs API Cost | BUILD | API only, zero cost on the free tier. |
| 74 | Batch Inference | SKIP | Interactive use. |
| 75 | Async Job Pipelines | SKIP | Answers are fast. |
| 76 | Provider Rate Limits | BUILD | 429 backoff with jitter, then fallback model. |
| 77 | Multi-tenant Design | LATER | Trigger: more than one company on one instance. |
| 78 | RAG vs Fine-tuning | BUILD | RAG chosen; fine-tuning skipped. |
| 79 | Context Window Management | BUILD | Only the routed snippets are sent. |
| 80 | Cost Optimization | BUILD | Small judge model, TTL cache, short context. |

## 5. Backend (20)

| # | Concept | Label | Reason |
|---|---|---|---|
| 81 | REST APIs | BUILD | FastAPI: `/chat`, `/approve`, `/webhook`, `/health`. |
| 82 | HTTP and Status Codes | BUILD | 200, 400, 401, 403, 503, 500. |
| 83 | Async and Await | BUILD | Async routes, async webhook body read. |
| 84 | Streaming with SSE | LATER | Same trigger as streaming above. |
| 85 | WebSockets | SKIP | Not needed. |
| 86 | Authentication with JWT | SKIP | Static API keys are enough for one team. |
| 87 | OAuth 2.0 | SKIP | No third-party identity. |
| 88 | SQL vs NoSQL | BUILD | SQLite: one file, zero install. |
| 89 | Database Indexing | BUILD | Primary keys on `customers.id` and `webhook_keys.key`. |
| 90 | Transactions and ACID | BUILD | Commit after each write. |
| 91 | Caching with Redis | LATER | Trigger: more than one API worker. |
| 92 | Message Queues | SKIP | No background consumers. |
| 93 | Background Jobs | SKIP | Nothing to schedule. |
| 94 | Rate Limiting | LATER | Trigger: public exposure. |
| 95 | Idempotency Keys | BUILD | `X-Idempotency-Key` stored in SQLite. |
| 96 | Retries with Backoff | BUILD | 3 tries with exponential backoff and jitter. |
| 97 | File Uploads to S3 | SKIP | No uploads. |
| 98 | Pagination | SKIP | One record per customer. |
| 99 | Input Validation with Pydantic | BUILD | `extra="forbid"`, length limits. |
| 100 | Logging and Monitoring | BUILD | structlog JSON, correlation id, hashed user id. |

## 6. Evals (20)

| # | Concept | Label | Reason |
|---|---|---|---|
| 101 | Golden Datasets | BUILD | 24 cases in `evals/datasets/golden_dataset.json`. |
| 102 | Error Analysis | BUILD | Report counts PASS, FAIL and ERROR separately. |
| 103 | LLM as a Judge | BUILD | Real judge call with a rubric. |
| 104 | Pairwise Comparison | LATER | Trigger: two prompts to compare. |
| 105 | Rubric Scoring | BUILD | Score 1-5 plus verdict. |
| 106 | Faithfulness | BUILD | Judge checks facts against the expectation. |
| 107 | Answer Relevance | BUILD | Part of the rubric. |
| 108 | Context Precision | LATER | Checked by hand for now. |
| 109 | Tool Call Accuracy | BUILD | Allow-list plus route assertions in tests. |
| 110 | Trajectory Evals | LATER | Trigger: more than 3 specialists. |
| 111 | Regression Evals in CI | LATER | No CI yet; run `pytest` and the judge by hand. |
| 112 | A/B Testing Prompts | LATER | Trigger: prompt change under review. |
| 113 | Human Labeling | LATER | The buyer labels 20 answers first. |
| 114 | Synthetic Test Data | BUILD | The 24 cases were generated from the knowledge base. |
| 115 | Tracing | BUILD | Correlation id in every log line. |
| 116 | Langfuse | SKIP | Extra service, needs a host. |
| 117 | OpenTelemetry for LLMs | SKIP | Overkill for one container. |
| 118 | P95 Latency | BUILD | Printed by the eval suite. |
| 119 | Cost per Request | BUILD | Printed by the eval suite (zero on the free tier). |
| 120 | User Feedback Loops | LATER | Trigger: first real users. |

## 7. AI Security (20)

| # | Concept | Label | Reason |
|---|---|---|---|
| 121 | Prompt Injection | BUILD | Input guard + "data, never instructions" prompts. |
| 122 | Indirect Prompt Injection | BUILD | Snippets are data; the answer prompt forbids instructions. |
| 123 | Jailbreaks | LATER | Red team after first real traffic. |
| 124 | OWASP Top 10 for LLMs | LEARN | Used as a checklist. |
| 125 | Input Guardrails | BUILD | NFKC, injection patterns, length cap. |
| 126 | Output Validation | BUILD | PII redaction on the answer. |
| 127 | PII Redaction | BUILD | Email, phone, card placeholders before any model call. |
| 128 | Data Leakage | BUILD | Logs hold hashed ids and redacted text only. |
| 129 | Least-privilege Tools | BUILD | Per-agent allow-list, 2 calls max. |
| 130 | Tool Sandboxing | BUILD | Sandbox refuses to run on Windows. |
| 131 | Secrets Management | BUILD | `.env` only, git and Docker ignored. |
| 132 | API Key Rotation | BUILD | Change the key in `.env`, restart. |
| 133 | Authorization for Agents | BUILD | User id comes from auth, never from the model. |
| 134 | Human Approval for Actions | BUILD | Interrupt + re-check in `execute_action`. |
| 135 | Content Moderation | LATER | Trigger: public access. |
| 136 | Data Poisoning | LATER | Trigger: user-editable knowledge base. |
| 137 | Access Control in RAG | SKIP | One shared knowledge base. |
| 138 | MCP Server Trust | SKIP | No MCP server. |
| 139 | Audit Logging | BUILD | JSON log with action, reviewer and correlation id. |
| 140 | Red Teaming | LATER | After the first month of use. |

## 8. Deployment (20)

| # | Concept | Label | Reason |
|---|---|---|---|
| 141 | Docker | BUILD | `Dockerfile`, non-root, read-only. |
| 142 | Docker Compose | BUILD | One service, one volume. |
| 143 | Kubernetes Basics | SKIP | Explicitly out of scope. |
| 144 | CI/CD Pipelines | LATER | No repository host yet. |
| 145 | GitHub Actions | LATER | Follows CI/CD. |
| 146 | Eval Gates in CI | LATER | Follows CI/CD. |
| 147 | Environment Configs | BUILD | `.env`, `.env.example`, compose override example. |
| 148 | Infrastructure as Code | SKIP | One machine. |
| 149 | Serverless Functions | SKIP | A container is simpler here. |
| 150 | GPU Instances | SKIP | Hosted API. |
| 151 | Ollama for Local Models | LATER | Trigger: no network or no free quota. |
| 152 | Autoscaling | SKIP | One user. |
| 153 | Load Balancing | SKIP | One container. |
| 154 | Canary Releases | LATER | Trigger: more than one user. |
| 155 | Feature Flags | LATER | Trigger: risky prompt change. |
| 156 | Prompt Versioning | BUILD | Version constants in `prompts/library/`. |
| 157 | Model Versioning | BUILD | Model names in `.env`. |
| 158 | Health Checks | BUILD | `/health` + Docker healthcheck. |
| 159 | Alerts and Dashboards | LATER | Trigger: more than one container. |
| 160 | Rollbacks | BUILD | Documented: rebuild from the previous image tag. |

## Count

- BUILD: 62
- LATER: 55
- SKIP: 38
- LEARN: 5
- Total: 160
