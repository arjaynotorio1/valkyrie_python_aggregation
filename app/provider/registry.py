"""Provider registry - discovers and instantiates enabled providers from config."""
from __future__ import annotations

from app.config import AppConfig, ProviderItemConfig
from app.pam.base import PamClient
from app.pam.factory import create_pam_client
from app.provider.base import BaseGameProvider
from app.provider.example import ExampleProvider

# Map config provider name -> provider class
PROVIDER_CLASSES: dict[str, type[BaseGameProvider]] = {
    "example": ExampleProvider,
    # Add more: "evolution": EvolutionProvider, "redtiger": RedTigerProvider, etc.
}


def get_registry(config: AppConfig) -> tuple[PamClient, list[tuple[str, BaseGameProvider]]]:
    """
    Build PAM client and list of (provider_name, provider_instance) for enabled providers.
    Returns (pam_client, [(name, provider), ...]).
    """
    pam = create_pam_client(config.pam)
    providers: list[tuple[str, BaseGameProvider]] = []
    for item in config.providers:
        if not item.enabled:
            continue
        cls = PROVIDER_CLASSES.get(item.name)
        if cls is None:
            continue  # skip unknown providers (or log warning)
        provider = cls(pam=pam, config=item.config)
        providers.append((item.name, provider))
    return pam, providers
