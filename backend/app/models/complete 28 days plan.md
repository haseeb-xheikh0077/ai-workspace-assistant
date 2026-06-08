Week 1 — Chat foundation (Days 1–5)
Day	One-liner
1 ✅
Wire Vue + Pinia + FastAPI + OpenAI: POST /api/chat, sessions, health check, one API contract.
2 ✅
Prompt engineering + config: SYSTEM_PROMPT, temperature/max_tokens/timeout, logging, GET /api/config, token count in UI.
3 ✅
Stream OpenAI replies token-by-token (SSE) so the UI shows text as it’s generated.
4 ✅
Polish chat UX: auto-scroll, empty state, clear chat, loading/error states, mobile-friendly layout.
5 ✅
Harden chat: input validation edge cases, retry on failure, document env/setup in README.
Week 2 — Structured outputs (Days 6–10)
Day	One-liner
6
Learn OpenAI tool/function calling: define one tool schema (e.g. extract_action_items).
7
Add Pydantic models for structured LLM output and validate JSON before returning to client.
8
Build POST /api/extract (or chat mode) that returns reliable JSON lists from user text.
9
Frontend button: “Extract action items” — display structured results in the UI.
10
Error handling + retries for bad/invalid JSON from the model; log and test edge cases.
Week 3 — Document Q&A with RAG (Days 11–15)
Day	One-liner
11
PDF upload endpoint: parse text with PyPDF, return document_id.
12
Chunk documents + generate embeddings with OpenAI; store in ChromaDB.
13
RAG query: embed question → retrieve top chunks → answer with GPT using context only.
14
Frontend: DocumentUpload.vue, doc list, chat scoped to a selected document.
15
Tune chunk size/overlap + system prompt (“answer only from context”); quick RAG eval tests.
Week 4 — Production RAG + memory (Days 16–20)
Day	One-liner
16
Docker Compose: PostgreSQL + pgvector; SQLAlchemy models for users/sessions/messages.
17
Move chat history from in-memory dict to Postgres (messages + chat_sessions).
18
Store document chunks + vectors in Postgres; add citations (page/snippet) to responses.
19
Migrate off Chroma (or dual-write) so one RAG pipeline uses Postgres only.
20
Security basics: env hardening, rate-limit sketch, threat notes; optional simple API-key auth.
Week 5 — Agents & tools (Days 21–25)
Day	One-liner
21
Intro LangGraph: 2-step graph (e.g. analyze → summarize) exposed via POST /api/agent.
22
Register tools: search_docs, create_task, summarize — agent picks and runs them.
23
Agent state in DB (agent_state JSONB); pass session_id / document_id through the graph.
24
One real workflow: “analyze text → extract items → create tasks” end-to-end in UI.
25
Human-in-the-loop: confirm before side effects; show step progress in the UI.
Week 6 — Ship it (Days 26–28)
Day	One-liner
26
Dockerize backend + frontend; docker compose up runs the full stack locally.
27
Deploy to Railway/Render: Postgres addon, env vars, public HTTPS URL.
28
Portfolio polish: README, architecture diagram, demo script, short screen recording.
Optional stretch (if ahead of schedule)
Day	One-liner
25+
Optional integrations: Gmail/Slack/Notion read-only prototype (not required for MVP).