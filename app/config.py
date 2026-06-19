"""Configuration loading from YAML and environment."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


def _env_override(value: Any) -> Any:
    """Replace ${VAR} and ${VAR:-default} in strings."""
    if not isinstance(value, str):
        return value
    out = value
    while "${" in out:
        start = out.index("${")
        end = out.index("}", start) + 1
        expr = out[start:end]
        var_part = expr[2:-1]
        if ":-" in var_part:
            var_name, default = var_part.split(":-", 1)
            out = out[:start] + os.environ.get(var_name.strip(), default.strip()) + out[end:]
        else:
            out = out[:start] + os.environ.get(var_part.strip(), "") + out[end:]
    return out


def _deep_env(data: Any) -> Any:
    if isinstance(data, dict):
        return {k: _deep_env(v) for k, v in data.items()}
    if isinstance(data, list):
        return [_deep_env(x) for x in data]
    if isinstance(data, str):
        return _env_override(data)
    return data


class ServerConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    operator_prefix: str = "/operator"
    provider_prefix: str = "/provider"


class PAMConfig(BaseModel):
    type: str = "generic_http"
    base_url: str = "http://localhost:9000"
    timeout_seconds: int = 10
    extra: dict[str, Any] = Field(default_factory=dict)


class ProviderItemConfig(BaseModel):
    name: str
    enabled: bool = True
    config: dict[str, Any] = Field(default_factory=dict)


class AppConfig(BaseModel):
    server: ServerConfig = Field(default_factory=ServerConfig)
    pam: PAMConfig = Field(default_factory=PAMConfig)
    providers: list[ProviderItemConfig] = Field(default_factory=list)


def load_config(path: str | Path) -> AppConfig:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    raw = yaml.safe_load(path.read_text()) or {}
    raw = _deep_env(raw)
    return AppConfig(**raw)
