from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Comma-separated origins for CORS, or "*" for any origin (fine when auth is Bearer-only).
    cors_origins: str = ""
    database_url: str = "sqlite:///./qais_reading.db"
    secret_key: str = "change-me-in-production-use-openssl-rand-hex-32"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7
    hybrid_content_weight: float = 0.55
    hybrid_collab_weight: float = 0.45
    # Blend taste-profile TF–IDF similarity into the content component (0 = off).
    taste_blend_weight: float = Field(default=0.22, ge=0.0, le=0.6)

    # Optional small LLM for natural tutor chat (Ollama local, or any OpenAI-compatible API).
    # Env: LLM_ENABLED=true, LLM_PROVIDER=ollama|openai_compatible, OLLAMA_MODEL=phi3:mini, etc.
    llm_enabled: bool = False
    llm_provider: Literal["ollama", "openai_compatible"] = "ollama"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "phi3:mini"
    openai_compatible_base_url: str = ""
    openai_compatible_api_key: str = ""
    openai_compatible_model: str = ""
    llm_timeout_seconds: float = Field(default=60.0, ge=5.0, le=300.0)
    llm_max_tokens: int = Field(default=220, ge=32, le=1024)


settings = Settings()


def cors_origins_and_credentials() -> tuple[list[str], bool]:
    """Return (allow_origins, allow_credentials). Use * origins without credentials."""
    raw = settings.cors_origins.strip()
    if raw == "*":
        return ["*"], False
    if raw:
        origins = [x.strip() for x in raw.split(",") if x.strip()]
        return origins, True
    return (
        [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:4173",
            "http://127.0.0.1:4173",
        ],
        True,
    )
