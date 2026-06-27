"""SoulMate AI — FastAPI application entrypoint.

A multi-user dating + matrimony platform:
  * JWT auth & rich profiles (casual + matrimonial fields)
  * Swipe-based discovery with mutual matching (Tinder-style)
  * Structured, filterable matrimony search (Jeevansaathi-style)
  * Chat between matches
  * Optional compatibility quiz feeding the matchmaking engine

Run:  uvicorn backend.main:app --reload
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import settings
from .database import init_db
from .routers import auth, discovery, matrimony, messages, profiles, quiz


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

app = FastAPI(title=settings.APP_NAME, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded photos at /media/*.
app.mount("/media", StaticFiles(directory=settings.UPLOAD_DIR), name="media")


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    return {"status": "ok", "app": settings.APP_NAME}


for r in (auth.router, profiles.router, discovery.router, matrimony.router,
          messages.router, quiz.router):
    app.include_router(r, prefix=settings.API_PREFIX)
