from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.config import cors_origins_and_credentials, settings
from app.database import Base, engine
import app.models  # noqa: F401 - register all ORM models with Base.metadata
from app.routers import auth, books, chapters, comprehension, recommend, taste, users
from app.services import books_loader
from app.services.recommender import invalidate_recommender_cache


@asynccontextmanager
async def lifespan(app: FastAPI):
    books_loader.load_books_raw.cache_clear()
    invalidate_recommender_cache()
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI-Based Book Recommendation and Comprehension Evaluation System",
    description="REST API for AI Reading Studio. Creator: Mohammad Qais.",
    version="1.0.0",
    lifespan=lifespan,
)

_origins, _cred = cors_origins_and_credentials()
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=_cred,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(books.router, prefix="/api")
app.include_router(chapters.router, prefix="/api")
app.include_router(recommend.router, prefix="/api")
app.include_router(comprehension.router, prefix="/api")
app.include_router(taste.router, prefix="/api")


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "llm": {
            "enabled": settings.llm_enabled,
            "provider": settings.llm_provider,
            "model": settings.ollama_model
            if settings.llm_provider == "ollama"
            else (settings.openai_compatible_model or None),
        },
    }


def _register_spa_static() -> None:
    """Serve Vite build from backend/static when present (production single-origin deploy)."""
    static_root = Path(__file__).resolve().parent.parent / "static"
    index = static_root / "index.html"
    if not index.is_file():
        return

    @app.get("/")
    async def spa_index():
        return FileResponse(index)

    @app.get("/{full_path:path}")
    async def spa_assets(full_path: str):
        candidate = static_root / full_path
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(index)


_register_spa_static()
