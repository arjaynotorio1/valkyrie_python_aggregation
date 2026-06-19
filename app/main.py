"""FastAPI application entrypoint - iGaming Aggregator."""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import load_config
from app.routes import register_routes

# Config path: env CONFIG_PATH or default configs/config.yml
CONFIG_PATH = os.environ.get("CONFIG_PATH", str(Path(__file__).resolve().parent.parent / "configs" / "config.yml"))

app = FastAPI(
    title="iGaming Aggregator",
    description="Open source game aggregator - operator and provider APIs for game launch, balance, debit, credit.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _get_config():
    from app.config import AppConfig

    if not Path(CONFIG_PATH).exists():
        return AppConfig()  # defaults only
    return load_config(CONFIG_PATH)


@app.on_event("startup")
async def startup() -> None:
    config = _get_config()
    register_routes(app, config)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "service": "iGaming Aggregator",
        "docs": "/docs",
        "health": "/health",
    }
