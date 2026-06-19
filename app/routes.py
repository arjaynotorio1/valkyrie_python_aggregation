"""Register operator and provider routes for each enabled provider."""
from __future__ import annotations

from fastapi import FastAPI

from app.config import AppConfig
from app.provider.registry import get_registry


def register_routes(app: FastAPI, config: AppConfig) -> None:
    """Add operator and provider routes to the FastAPI app."""
    _, providers = get_registry(config)
    op_prefix = config.server.operator_prefix
    prov_prefix = config.server.provider_prefix

    for name, provider in providers:
        op_router = provider.operator_router(prefix=f"{op_prefix}/{name}")
        app.include_router(op_router)
        prov_router = provider.provider_router(prefix=f"{prov_prefix}/{name}")
        app.include_router(prov_router)
