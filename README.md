# AI-Reading-Studio

**AI Reading Studio** is a full-stack web application for discovering books, tracking reading progress, and practicing comprehension—while training a **hybrid recommender** from ratings, quizzes, free-text preferences, and per-book reflections.

**Creator:** Mohammad Qais (see app footer and API metadata).

---

## What this project does

### For readers

- **Accounts** — Register and sign in (JWT). Profile stores name, favorite genres, and monthly reading goals (used to seed recommendations before you rate many books).
- **Discover** — Browse a catalog of titles with **search** (title, author, genre, description) and **filters**: genre, reading mode, author substring, publication year range. See hybrid scores on “For you” cards.
- **Three catalog modes**
  - **Read in app (chapters)** — Full public-domain chapter text (e.g. Project Gutenberg). Chapter reader plus an optional **scripted chapter tutor** after each chapter (checks understanding; not a graded exam).
  - **Licensed — link out** — In-copyright books: cover, Open Library / retailer link, then **comprehension questions** answered from memory after reading elsewhere.
  - **Quiz on passage (legacy)** — Short in-app passage plus quiz where configured.
- **Recommendations (“For you”)** — Blend of **content similarity** (book text + your taste/reflection text), **collaborative filtering** from star ratings, optional **genre tweaks** from quiz performance, and configurable **taste blend** weight.
- **Comprehension** — Open-ended answers compared to reference answers via **TF–IDF semantic similarity**; **TextBlob** adds a simple sentiment readout.
- **Global taste notes** — Optional prompts (`backend/data/taste_questions.json`); answers feed the same **TF–IDF preference blob** as books (not graded).
- **Book-specific reflections** — Prompts per title from `backend/data/book_reflections.json` (merged with defaults); saved per book and folded into recommendations like taste text.
- **Favorites** — Save titles; shown as full cards on the dashboard; **Favorite** / **Unfavorite** everywhere relevant.
- **Progress** — History of comprehension attempts and chapter tutor sessions with scores and dates.
- **How it works** — In-app page explaining behavior (no separate doc required for end users).

### For operators / developers

- **REST API** — FastAPI, OpenAPI at `/docs` when running the server.
- **SQLite** by default (`qais_reading.db`); suitable for local demos. Production hosts should plan for persistence or Postgres if you outgrow SQLite.
- **Single-container deploy** — `Dockerfile` builds the Vite frontend and serves the SPA from `backend/static` while exposing `/api` on the same origin (`DEPLOY.md`).

---

## Architecture (high level)

| Layer | Role |
| ----- | ---- |
| **Frontend** | React (Vite), React Router, Axios to `/api`. Auth token in `localStorage`. |
| **Backend** | FastAPI routers under `/api`: auth, users, books (list, facets, favorites, ratings, reflections), chapters & tutor, comprehension, recommendations, taste. |
| **ML / scoring** | `scikit-learn` TF–IDF for book vectors, taste/reflection blobs, comprehension similarity; TextBlob sentiment; hybrid weights from `app/config.py`. |
| **Data** | `backend/data/books.json` catalog; `backend/data/corpus/` chapter text for in-app titles; JSON for taste and reflection prompts. |

### Hybrid recommender (simplified)

1. **Content track** — TF–IDF profile from liked genres/high ratings + optional blend of **taste + reader reflection** text vs. each book’s description metadata.
2. **Collaborative track** — User–user style similarity on star ratings (needs overlapping users to matter).
3. **Quiz genre multipliers** — Slight up/down weight by genre based on past comprehension scores.
4. Normalized and combined with configured **content vs. collaborative** weights (`hybrid_content_weight`, `hybrid_collab_weight`) and **taste blend** (`taste_blend_weight`).

Exact defaults live in `backend/app/config.py` (overridable via environment).

---

## Repository layout

```
backend/
  app/                 # FastAPI app, routers, models, services
  data/
    books.json         # Catalog (ids, modes, external links, quiz metadata)
    book_reflections.json
    taste_questions.json
    corpus/            # Chapter .txt + chapters_meta per slug
  scripts/             # e.g. corpus builders
  requirements.txt
frontend/
  src/                 # React UI (pages, components, styles)
  package.json
Dockerfile             # Multi-stage: build UI → serve via uvicorn + static/
DEPLOY.md              # Hosting (Render, Railway, Docker run)
```

---

## Prerequisites

- **Python** 3.11+ (3.12+ recommended; project uses numpy / scikit-learn wheels).
- **Node.js** 18+ for the frontend toolchain.

---

## Local development

### 1. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH = "."
# Optional: copy .env — set SECRET_KEY for anything beyond solo dev
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- API: `http://127.0.0.1:8000`
- Interactive docs: `http://127.0.0.1:8000/docs`
- Health: `GET /api/health`

### 2. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` — Vite **proxies `/api`** to port **8000**.

Use **either** `localhost` **or** `127.0.0.1` consistently (tokens are per origin). If you change `SECRET_KEY`, sign out and sign in again.

### 3. Production-style UI from same machine (optional)

Build the SPA and copy it into `backend/static`, then run only uvicorn — one origin, no Vite proxy:

```powershell
cd frontend
npm run build
# Copy dist/* into backend/static/ (folder is gitignored)
cd ..\backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` — API remains at `/api/*`.

---

## Configuration (environment)

| Variable | Purpose |
| -------- | ------- |
| `SECRET_KEY` | JWT signing — **required** for shared or production deploys. |
| `DATABASE_URL` | SQLAlchemy URL (default SQLite in backend folder). |
| `CORS_ORIGINS` | Comma-separated origins, or `*` (see `app/config.py`). Same-origin Docker deploy often needs no change. |
| `HYBRID_CONTENT_WEIGHT`, `HYBRID_COLLAB_WEIGHT` | Hybrid mix (defaults in config). |
| `TASTE_BLEND_WEIGHT` | How strongly taste/reflection TF–IDF blends into the content score. |
| LLM variables | See **Optional LLM** below — app works fully with LLM **disabled**. |

Place values in `backend/.env` (see `pydantic-settings` in `app/config.py`).

---

## Catalog and content

- **`backend/data/books.json`** — Each entry: `id`, `title`, `author`, `genre`, `content_mode` (`chapters` | `external` | `legacy`), optional `corpus_slug`, `external_read_url`, `cover_image_url`, comprehension `questions` with `reference_answer`, etc.
- **In-app chapters** — Text under `backend/data/corpus/<slug>/`. Regenerate scripts if needed: `backend/scripts/build_corpus.py` (see script docstrings).
- **External titles** — No full text in repo; Open Library / ISBN-style links and covers; quizzes reference themes, not verbatim copyrighted text.
- **Tutor scripts** — Curated prompts in `backend/app/services/tutor_bank.py`; missing chapters fall back to generated prompts from chapter text.

---

## Optional LLM (chapter tutor polish only)

The core product **does not require** any LLM. Comprehension, recommendations, and the default **static** chapter tutor all work offline from models and rules.

When enabled, a small model may **rephrase** tutor lines (openings, hints, praise) while **keeping scripted facts** as guardrails. If the LLM is off or unreachable, behavior falls back to static text.

**Ollama (local)**

```powershell
ollama pull phi3:mini
```

`backend/.env` example:

```env
LLM_ENABLED=true
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=phi3:mini
```

**OpenAI-compatible endpoint** (Groq, Together, LM Studio, etc.):

```env
LLM_ENABLED=true
LLM_PROVIDER=openai_compatible
OPENAI_COMPATIBLE_BASE_URL=https://api.example.com/v1
OPENAI_COMPATIBLE_API_KEY=your_key
OPENAI_COMPATIBLE_MODEL=your-model-id
```

`GET /api/health` reports whether the LLM is enabled and which model is configured.

---

## Deployment (public URL)

See **`DEPLOY.md`** for Docker, Render, Railway, and environment checklist (including `SECRET_KEY`).

The **`Dockerfile`** at the repo root builds the frontend and runs **one process**: FastAPI + static SPA, so users hit a **single HTTPS URL**.

---

## API surface (quick reference)

All JSON APIs are under **`/api`** (prefix applied in `app/main.py`):

- **Auth** — register, login, JWT.
- **Users** — profile CRUD.
- **Books** — list with filters & search, facets, detail, favorites, ratings, reading events, **reflection questions/responses**.
- **Chapters** — text, tutor session start/reply.
- **Comprehension** — submit answers, scored results.
- **Recommendations** — personalized list with hybrid breakdown fields.
- **Taste** — global question list, submit responses.

Full schemas: **`/docs`** when the server is running.

---

## Security notes

- Change **`SECRET_KEY`** for any deployment that others can reach.
- Do **not** commit `.env`, database files, or tokens.
- Treat optional LLM API keys like any production secret.

---

## License / legal

- **Public-domain** chapter text is included for bundled titles (e.g. Gutenberg).
- **Licensed / external** entries link out; users must comply with copyright and regional laws when obtaining books.

---

## Further reading

- **`DEPLOY.md`** — Hosting and Docker.
- **In-app “How it works”** — User-facing explanation of modes, scoring, and privacy-minded limitations.
