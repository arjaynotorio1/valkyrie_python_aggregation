"""Game provider modules - each provider implements Operator + Provider routes."""
from app.provider.base import BaseGameProvider
from app.provider.registry import get_registry

__all__ = ["BaseGameProvider", "get_registry"]
