# Multi-stage: build React (Vite), run FastAPI + serve static SPA from backend/static
# Build from repository root: docker build -t ai-reading-studio .

FROM node:20-alpine AS frontend-builder
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim-bookworm AS runtime

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/backend \
    PORT=8000

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r ./requirements.txt

COPY backend/ ./backend/
COPY --from=frontend-builder /frontend/dist ./backend/static

WORKDIR /app/backend

EXPOSE 8000

# Render/Railway set PORT; default 8000 for local Docker
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
