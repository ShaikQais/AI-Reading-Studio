# AI-Reading-Studio

## AI-Based Book Recommendation and Comprehension Evaluation System

End-to-end implementation of the academic specification: hybrid recommendations (content-based TF–IDF + collaborative filtering from ratings), comprehension scoring (TF–IDF semantic similarity + TextBlob sentiment), secure accounts, reading events, favorites, and progress history.

## Prerequisites

- Python 3.11+ (tested on 3.14 with wheels for `numpy` / `scikit-learn`)
- Node.js 16+ (18+ recommended) for the web UI

## Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH="."
uvicorn app.main:app --reload --port 8000
```

API base: `http://127.0.0.1:8000` · OpenAPI: `/docs`

### Full-length public-domain chapters

`backend/data/books.json` lists both **in-app** public-domain chapter books and **licensed** “read elsewhere” entries (Open Library links to borrow/buy/subscribe, cover art, and `reference_answer` questions). Several Gutenberg titles ship with real text under `backend/data/corpus/`. To refresh the corpus after deleting that folder:

```powershell
cd backend
.\.venv\Scripts\python.exe scripts\build_corpus.py
```

Modern bestsellers are **not** bundled as full text: they remain in copyright. For those titles you can use **`content_mode`: `"external"`** in `backend/data/books.json`: store a cover URL, outbound read link (library / retailer / catalog), and comprehension **questions** with **reference_answer** entries. The UI shows the cover and link, then unlocks Q&amp;A after the reader taps **done reading**.

Hand-tuned **chapter-end tutor chats** (story questions, hints, praise) live in `backend/app/services/tutor_bank.py`; chapters without a hand script get a sensible default tutor generated from the chapter text.

### Optional small LLM (less robotic tutor)

The API can **rephrase** openings, hints, praise, next questions, and closings using a small model while **keeping your curated facts** as guardrails. If the LLM is off or unreachable, text falls back to the static scripts.

**Option A — Ollama (easiest locally)**  
Install [Ollama](https://ollama.com/), then pull a small model, for example:

```powershell
ollama pull phi3:mini
```

Create `backend/.env`:

```env
LLM_ENABLED=true
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=phi3:mini
```

**Option B — OpenAI-compatible API** (Groq, Together, LM Studio, vLLM, etc.):

```env
LLM_ENABLED=true
LLM_PROVIDER=openai_compatible
OPENAI_COMPATIBLE_BASE_URL=https://api.groq.com/openai/v1
OPENAI_COMPATIBLE_API_KEY=your_key_here
OPENAI_COMPATIBLE_MODEL=llama-3.1-8b-instant
```

`GET /api/health` reports `llm.enabled` and `llm.model` so you can confirm configuration after restart.

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The dev server proxies `/api` to port 8000.

**If book pages fail:** stay on **either** `localhost` **or** `127.0.0.1` consistently (tokens live in `localStorage` per origin). Run `npm run preview` only with the backend up—the preview server now proxies `/api` like dev. If you changed `backend/.env` `SECRET_KEY`, sign out and sign in again.

Global **reading-taste** prompts live in `backend/data/taste_questions.json`; answers are stored per user and blended into recommendation **content similarity** (`taste_blend_weight` in settings / env). They are preference questions, not comprehension scoring.

## Optional: B-grade embeddings

The report cites BERT-style models. To swap in sentence transformers (heavier, needs PyTorch), extend `app/services/comprehension.py`; the default path matches the methodology (TF–IDF similarity + sentiment) and runs on modest hardware.

## Security note

Set `SECRET_KEY` in `backend/.env` for any shared deployment. The default is for local development only.
