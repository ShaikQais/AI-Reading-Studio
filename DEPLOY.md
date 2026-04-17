# Deploy AI Reading Studio (public URL)

The app is designed for **one public URL**: FastAPI serves the React build from `backend/static` and the API under `/api`, so `axios` calls to `/api` work without extra configuration.

## Before you deploy

1. **Generate a production secret** (JWT signing):

   ```bash
   openssl rand -hex 32
   ```

2. Set environment variable **`SECRET_KEY`** to that value on your host (never commit it).

3. Optional: **`CORS_ORIGINS`** — If the UI and API share the same origin (recommended), you can omit this. If you ever split them (e.g. UI on Vercel, API elsewhere), set:

   ```text
   CORS_ORIGINS=https://your-frontend-domain.com
   ```

   Or use `*` if you accept any origin (Bearer tokens only; fine for demos).

4. **SQLite** on free tiers is usually **ephemeral** (data resets when the container restarts). For persistent users/data, attach a disk or switch `DATABASE_URL` to a managed Postgres (requires code/schema changes).

---

## Option A — Render.com (Docker)

1. Push this repository to **GitHub** (or GitLab).
2. Create a **Web Service** → Connect the repo.
3. **Runtime:** Docker  
   **Dockerfile path:** `Dockerfile`  
   **Docker context:** repository root (`.`).
4. **Environment** (minimum):

   | Key          | Value                         |
   | ------------ | ----------------------------- |
   | `SECRET_KEY` | output of `openssl rand -hex 32` |
   | `CORS_ORIGINS` | `*` (optional if same-origin only) |

5. Deploy. Render assigns a URL like **`https://your-service.onrender.com`** — share that link.

**Cold starts:** Free instances sleep after idle; first load may take ~30–60 seconds.

**Health check path:** `/api/health`

---

## Option B — Railway.app

1. New Project → Deploy from GitHub repo.
2. Railway detects the **Dockerfile** at the repo root.
3. Add variables `SECRET_KEY` (and optionally `CORS_ORIGINS`).
4. Generate a **public domain** in the service settings — use that URL.

---

## Option C — Run Docker locally / on your VPS

From the **repository root**:

```bash
docker build -t ai-reading-studio .
docker run --rm -p 8000:8000 \
  -e SECRET_KEY="paste-long-random-hex" \
  -e CORS_ORIGINS="*" \
  ai-reading-studio
```

Open **http://localhost:8000** — same origin as **http://localhost:8000/api**.

For a VPS, put **Caddy** or **nginx** in front with HTTPS and proxy to port 8000.

---

## What you cannot get from code alone

A **shareable HTTPS link** must come from **your** hosting account (Render, Railway, Fly.io, a VPS, etc.). This repo gives you the container and steps; you complete deploy in the dashboard and copy the generated URL.

---

## Creator

**Mohammad Qais** — see app footer and API description.
