"""Application configuration.

All values can be overridden with environment variables, so the same code runs
locally, in CI, and in production without edits.
"""
from __future__ import annotations

import os
from functools import lru_cache


class Settings:
    # --- Core ---
    APP_NAME: str = "SoulMate AI"
    API_PREFIX: str = "/api"

    # --- Database ---
    # Defaults to a local SQLite file; point DATABASE_URL at Postgres in prod.
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./soulmate.db")

    # --- Auth ---
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-change-me-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "10080"))  # 7 days

    # --- Uploads ---
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    MAX_UPLOAD_BYTES: int = int(os.getenv("MAX_UPLOAD_BYTES", str(5 * 1024 * 1024)))  # 5 MB
    ALLOWED_IMAGE_TYPES: set[str] = {"image/jpeg", "image/png", "image/webp"}

    # --- CORS ---
    CORS_ORIGINS: list[str] = os.getenv(
        "CORS_ORIGINS", "http://localhost:3000,http://localhost:3001"
    ).split(",")

    # --- Discovery ---
    DEFAULT_FEED_SIZE: int = 20


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
