# AI Workspace Assistant

A full-stack AI chat application built day-by-day over a 28-day learning roadmap. Today it is a **streaming chat assistant** (Vue 3 + FastAPI + OpenAI). Later weeks add structured outputs, RAG over PDFs, PostgreSQL, and LangGraph agents.

**Read this README first.** It covers setup, how to run the app, project layout, API contract, workflow, and what to build next — no separate onboarding call required.

---

## Table of contents

1. [What this project does today](#what-this-project-does-today)
2. [Tech stack](#tech-stack)
3. [Prerequisites](#prerequisites)
4. [Quick start (5 minutes)](#quick-start-5-minutes)
5. [Running backend and frontend](#running-backend-and-frontend)
6. [Environment variables](#environment-variables)
7. [Project structure](#project-structure)
8. [How the app works](#how-the-app-works)
9. [API reference](#api-reference)
10. [Development workflow](#development-workflow)
11. [Roadmap and current progress](#roadmap-and-current-progress)
12. [Troubleshooting](#troubleshooting)
13. [Security and secrets](#security-and-secrets)
14. [Additional docs in this repo](#additional-docs-in-this-repo)

---

## What this project does today

| Feature | Status |
|---------|--------|
| Chat UI (Vue 3 + Pinia) | Done |
| FastAPI backend with health check | Done |
| OpenAI chat completions | Done |
| Session memory (in-memory, per server process) | Done |
| Configurable system prompt, model, temperature | Done |
| SSE streaming (token-by-token replies) | Done |
| UX polish: empty state, clear chat, mobile layout | Done |
| Input validation + retry on failure | Done |
| PDF upload / RAG | Not yet (Week 3) |
| PostgreSQL persistence | Not yet (Week 4) |
| Agents / LangGraph | Not yet (Week 5) |
| Docker / deployment | Not yet (Week 6) |

---

## Tech stack

| Layer | Technology |
|-------|------------|
| Frontend | Vue 3, Pinia, Vite, Tailwind CSS 4 |
| Backend | Python 3.10+, FastAPI, Uvicorn, Pydantic |
| AI | OpenAI API (`gpt-4o-mini` by default) |
| Session storage | In-memory Python dict (temporary; Postgres in Week 4) |

---

## Prerequisites

Install these before you start:

| Tool | Version | Check with |
|------|---------|------------|
| **Python** | 3.10 or newer | `python3 --version` |
| **Node.js** | 20.19+ or 22.12+ (Vite 8 requirement) | `node --version` |
| **npm** | Comes with Node | `npm --version` |
| **Git** | Any recent version | `git --version` |
| **OpenAI API key** | With billing/credits | [platform.openai.com](https://platform.openai.com) |

You also need internet access for `pip install`, `npm install`, and OpenAI API calls.

---

## Quick start (5 minutes)

### 1. Clone and enter the repo

```bash
git clone <repository-url>
cd ai-workspace-assistant
```

### 2. Backend setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` and set your real OpenAI key:

```env
OPENAI_API_KEY=sk-your-actual-key-here
```

### 3. Frontend setup

```bash
cd ../frontend
npm install
cp .env.example .env
```

`frontend/.env` defaults to `VITE_API_URL=http://localhost:8000` — leave that for local dev.

### 4. Run both servers (two terminals)

**Terminal 1 — backend:**

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 — frontend:**

```bash
cd frontend
npm run dev
```

### 5. Open the app

| URL | Purpose |
|-----|---------|
| [http://localhost:5173](http://localhost:5173) | Chat UI (main app) |
| [http://localhost:8000/api/health](http://localhost:8000/api/health) | Backend health check |
| [http://localhost:8000/docs](http://localhost:8000/docs) | Interactive API docs (Swagger) |

Send a message in the UI. You should see the assistant reply **stream in word by word**.

---

## Running backend and frontend

### Backend

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- `--reload` restarts the server when you edit Python files.
- The app loads config from `backend/.env` (working directory must be `backend/`).
- Stop with `Ctrl+C`.

**Verify backend is up:**

```bash
curl http://localhost:8000/api/health
# {"status":"healthy","timestamp":"..."}

curl http://localhost:8000/api/config
# {"app_name":"...","model":"gpt-4o-mini","api_key_configured":true,...}
```

### Frontend

```bash
cd frontend
npm run dev
```

Other useful commands:

```bash
npm run build    # production build → frontend/dist/
npm run preview  # preview production build locally
```

Stop with `Ctrl+C`.

### Order matters

Always start **backend first**, then frontend. The UI calls `http://localhost:8000` on load and when you send messages.

---

## Environment variables

### Backend (`backend/.env`)

Copy from `backend/.env.example`. Never commit `backend/.env`.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | **Yes** (for chat) | — | Your OpenAI API key. Placeholder `your-openai-api-key-here` will fail chat requests. |
| `OPENAI_MODEL` | No | `gpt-4o-mini` | Chat model name |
| `OPENAI_EMBEDDING_MODEL` | No | `text-embedding-3-small` | For RAG (Week 3+) |
| `OPENAI_TIMEOUT_SECONDS` | No | `60` | Request timeout |
| `OPENAI_MAX_TOKENS` | No | `2000` | Max tokens per reply |
| `OPENAI_TEMPERATURE` | No | `0.7` | 0 = deterministic, 2 = creative |
| `SYSTEM_PROMPT` | No | Built-in default | Override assistant personality/rules |
| `DEBUG` | No | `False` | Verbose mode |
| `LOG_LEVEL` | No | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `CORS_ORIGINS` | No | `["http://localhost:5173",...]` | JSON array of allowed frontend origins |
| `DATABASE_URL` | No | `sqlite:///./app.db` | Used in later weeks |
| `APP_NAME` | No | `AI Workspace Assistant` | Shown in logs and `/api/config` |

### Frontend (`frontend/.env`)

Copy from `frontend/.env.example`. Never commit `frontend/.env`.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `VITE_API_URL` | No | `http://localhost:8000` | Backend base URL (no trailing slash) |

After changing `frontend/.env`, restart `npm run dev`.

---

## Project structure

```
ai-workspace-assistant/
├── README.md                          # This file — start here
├── backend/
│   ├── .env.example                   # Template for secrets (copy to .env)
│   ├── requirements.txt               # Python dependencies
│   ├── venv/                          # Local virtualenv (gitignored)
│   └── app/
│       ├── main.py                    # FastAPI app entry point
│       ├── config.py                  # Settings from .env
│       ├── models/
│       │   ├── chat.py                # ChatRequest / ChatResponse
│       │   ├── config.py              # Public config response model
│       │   └── complete 28 days plan.md # Day-by-day build roadmap
│       ├── routes/
│       │   ├── chat.py                # POST /api/chat, /api/chat/stream
│       │   ├── config_route.py        # GET /api/config
│       │   └── health.py              # GET /api/health
│       ├── services/
│       │   ├── llm.py                 # OpenAI client (stream + non-stream)
│       │   └── session_store.py       # In-memory chat history
│       └── utils/
│           └── logger.py              # Logging setup
└── frontend/
    ├── .env.example
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.vue                    # Root component
        ├── main.js                    # Vue bootstrap
        ├── components/
        │   └── ChatInterface.vue      # Main chat UI
        ├── services/
        │   └── api.js                 # fetch + SSE client + auto-retry
        ├── stores/
        │   └── chatStore.js           # Pinia state (messages, session)
        └── utils/
            └── validation.js          # Message length / empty checks
```

```
backend/tests/
└── test_chat_validation.py    # Pydantic ChatRequest edge cases
```

---

## How the app works

### Request flow (streaming — default in UI)

```
Browser (ChatInterface)
  → chatStore.sendMessage()
  → api.js sendMessageStream()  [POST /api/chat/stream]
  → chat.py event_generator()
  → llm.py stream_response()    [OpenAI stream=True]
  → SSE events back to browser:
       { type: "session", session_id }
       { type: "token", content: "Hello" }  (many times)
       { type: "done", tokens_used: 42 }
  → chatStore appends tokens to assistant bubble
  → session_store saves user + full assistant message
```

### Session memory

- Each conversation has a `session_id` (UUID).
- History is stored in `session_store.py` as an **in-memory dict**.
- Restarting the backend **clears all sessions**.
- Postgres migration is planned for **Day 17** (Week 4).

### Non-streaming fallback

`POST /api/chat` still exists and returns one JSON response. The UI uses streaming by default; use the non-streaming endpoint for curl, tests, or debugging.

### Validation and retry (Day 5)

**Backend** (`ChatRequest` in `models/chat.py`):

- Trims message whitespace; rejects blank or whitespace-only input (422).
- Enforces max length 10,000 characters.
- Validates `session_id` as a UUID when provided.

**Frontend** (`utils/validation.js`):

- Same rules before send; shows inline error in the banner.
- Character counter under the textarea (warns at 90% of limit).

**Retry**:

- `api.js` auto-retries up to 2 times on transient errors (network, timeout, 502/504/429).
- Failed assistant replies show a **Retry** button in the error banner.
- Retry re-streams the last user message without duplicating it.

**Run validation tests:**

```bash
cd backend
source venv/bin/activate
pytest tests/test_chat_validation.py -v
```

---

## API reference

Base URL: `http://localhost:8000`

### `GET /api/health`

Health check. Works without an OpenAI key.

```bash
curl http://localhost:8000/api/health
```

### `GET /api/config`

Public settings for the UI (no secrets).

```bash
curl http://localhost:8000/api/config
```

### `POST /api/chat`

Non-streaming chat.

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!", "use_rag": false}'
```

**Request body:**

```json
{
  "session_id": "optional-uuid-or-null",
  "message": "Your question",
  "use_rag": false
}
```

**Response:**

```json
{
  "session_id": "uuid",
  "message": "Assistant reply",
  "sources": null,
  "tokens_used": 120
}
```

### `POST /api/chat/stream`

Streaming chat via **Server-Sent Events (SSE)**. This is what the UI uses.

```bash
curl -N -X POST http://localhost:8000/api/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!", "use_rag": false}'
```

**SSE event types:**

| `type` | Payload | When |
|--------|---------|------|
| `session` | `session_id` | First event |
| `token` | `content` (string) | Each text chunk |
| `done` | `tokens_used` | Stream finished |
| `error` | `message`, `status` | OpenAI or server error |

`use_rag: true` returns **501** — RAG is not implemented yet.

Full interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Development workflow

### Branching

We build **one day at a time** on feature branches:

```bash
git checkout main
git pull origin main
git checkout -b day-5
# ... implement Day 5 work ...
git add <files>
git commit -m "Day 5: <short description>"
git push -u origin day-5
# Open a PR into main
```

Branch naming: `day-1`, `day-2`, … `day-28`.

### Commit message style

Follow existing history:

```
Day 3: Stream chat replies via SSE end to end.

Add POST /api/chat/stream with token-by-token OpenAI streaming, keep
/api/chat as non-streaming fallback, and wire the Vue UI to render
assistant text live with streaming state and token count.
```

- First line: `Day N: <what shipped>`
- Optional body: 1–3 sentences on why / scope

### Where to make changes

| Task | Primary files |
|------|----------------|
| New API endpoint | `backend/app/routes/`, register in `main.py` |
| OpenAI / LLM logic | `backend/app/services/llm.py` |
| Request/response shapes | `backend/app/models/` |
| Chat UI | `frontend/src/components/ChatInterface.vue` |
| API client | `frontend/src/services/api.js` |
| App state | `frontend/src/stores/chatStore.js` |
| Config / env | `backend/app/config.py`, `.env.example` files |

### Manual smoke test (run before every PR)

1. Backend health: `curl http://localhost:8000/api/health`
2. Config loads: UI header shows model name
3. Send a message → reply streams in
4. Send a follow-up → assistant remembers context (same tab)
5. Clear chat → empty state returns
6. Resize to mobile width → layout still usable

---

## Roadmap and current progress

The full day-by-day plan lives in:

**`backend/app/models/complete 28 days plan.md`**

### Week 1 — Chat foundation (Days 1–5)

| Day | Status | Goal |
|-----|--------|------|
| 1 | Done | Vue + FastAPI + OpenAI end-to-end |
| 2 | Done | Prompt engineering, config, logging |
| 3 | Done | SSE streaming |
| 4 | Done | UX polish (empty state, clear chat, mobile) |
| 5 | Done | Harden chat: validation, retry, README (this file) |

**Week 1 complete.** Next up: **Day 6** — OpenAI function/tool calling.

### Later weeks (not started)

- **Week 2 (6–10):** Structured outputs, function calling
- **Week 3 (11–15):** PDF upload, RAG with ChromaDB
- **Week 4 (16–20):** PostgreSQL + pgvector, citations
- **Week 5 (21–25):** LangGraph agents and tools
- **Week 6 (26–28):** Docker, deploy, portfolio polish

When you join, check `complete 28 days plan.md` for the latest day markers (✅).

---

## Troubleshooting

### `OPENAI_API_KEY is missing` or chat fails immediately

- Set a real key in `backend/.env` (not `your-openai-api-key-here`).
- Restart uvicorn after editing `.env`.
- UI shows **“API key not configured”** in the header when the key is missing.

### `Invalid OpenAI API key` (401)

- Key is wrong or revoked. Generate a new one at [platform.openai.com/api-keys](https://platform.openai.com/api-keys).

### `OpenAI quota exceeded` (429)

- Add billing/credits on your OpenAI account.

### Frontend cannot reach backend / CORS errors

- Backend must be running on port 8000.
- `frontend/.env` → `VITE_API_URL=http://localhost:8000`
- `backend/.env` → `CORS_ORIGINS` must include `http://localhost:5173`
- Restart both servers after env changes.

### `Model not found` (400)

- Set `OPENAI_MODEL=gpt-4o-mini` in `backend/.env` (or another model your account can access).

### Session memory lost after restart

- Expected. Sessions are in-memory until Week 4. Same `session_id` only works while the backend process is running.

### `npm run dev` warns about Node version

- Vite 8 needs Node **20.19+** or **22.12+**. Upgrade Node if the dev server fails.

### Port already in use

```bash
# Find process on 8000 or 5173
lsof -i :8000
lsof -i :5173
# Kill or use a different port:
uvicorn app.main:app --reload --port 8001
# Then set VITE_API_URL=http://localhost:8001 in frontend/.env
```

### Streaming shows nothing / hangs

- Check backend terminal for errors.
- Test with curl: `curl -N -X POST http://localhost:8000/api/chat/stream -H "Content-Type: application/json" -d '{"message":"hi"}'`
- Confirm firewall/VPN is not blocking `api.openai.com`.

---

## Security and secrets

- **Never commit** `backend/.env`, `frontend/.env`, or API keys.
- `.gitignore` already excludes these — do not force-add them.
- `GET /api/config` exposes only safe fields (`api_key_configured: true/false`, never the key itself).
- Do not paste real API keys in PRs, issues, or chat logs.

---

## Additional docs in this repo

| File | Contents |
|------|----------|
| `backend/app/models/complete 28 days plan.md` | Day-by-day build checklist |
| `# 🏗️ PROJECT ARCHITECTURE - Copy This S.ini` | Target folder layout and schema (reference) |
| `# 🤖 AI Workspace Assistant - Complete P.md` | Product vision, use cases, feature overview |

---

## Getting help

1. Read this README and the troubleshooting section.
2. Check `backend/app/models/complete 28 days plan.md` for what should exist on your day.
3. Inspect backend logs in the uvicorn terminal.
4. Use browser DevTools → Network tab → `chat/stream` for SSE debugging.
5. Try endpoints in [http://localhost:8000/docs](http://localhost:8000/docs).

---

**You are ready to develop.** Clone, configure `.env`, run both servers, open [http://localhost:5173](http://localhost:5173), and pick up from the next unchecked day in the 28-day plan.
