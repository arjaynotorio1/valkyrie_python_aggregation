"""Factory to create PAM client from config."""
from app.config import PAMConfig
from app.pam.base import PamClient
from app.pam.generic_http import GenericHttpPamClient
from app.pam.mock_pam import MockPamClient


def create_pam_client(config: PAMConfig) -> PamClient:
    """Create PAM client based on config type."""
    if config.type == "mock":
        return MockPamClient()
    if config.type == "generic_http":
        return GenericHttpPamClient(
            base_url=config.base_url,
            timeout_seconds=float(config.timeout_seconds),
        )
    raise ValueError(f"Unknown PAM type: {config.type}")
