"""PAM client interface - all PAM implementations must fulfil this."""
from __future__ import annotations

from abc import ABC, abstractmethod

from app.schemas.pam import (
    PamBalanceResponse,
    PamCreditRequest,
    PamCreditResponse,
    PamDebitRequest,
    PamDebitResponse,
    PamRefundRequest,
    PamRefundResponse,
    PamRollbackRequest,
    PamRollbackResponse,
)


class PamClient(ABC):
    """Interface for Player Account Management. Used by provider modules."""

    @abstractmethod
    async def get_balance(self, player_id: str, currency: str = "USD") -> PamBalanceResponse:
        """Return current balance for player."""
        ...

    @abstractmethod
    async def debit(self, request: PamDebitRequest) -> PamDebitResponse:
        """Debit (stake) from player balance."""
        ...

    @abstractmethod
    async def credit(self, request: PamCreditRequest) -> PamCreditResponse:
        """Credit (win) to player balance."""
        ...

    @abstractmethod
    async def refund(self, request: PamRefundRequest) -> PamRefundResponse:
        """Refund a previous debit."""
        ...

    @abstractmethod
    async def rollback(self, request: PamRollbackRequest) -> PamRollbackResponse:
        """Rollback a previous credit."""
        ...
