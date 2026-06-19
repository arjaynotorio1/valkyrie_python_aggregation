"""Base class for game provider modules."""
from __future__ import annotations

from abc import ABC
from typing import Any

from fastapi import APIRouter

from app.pam.base import PamClient
from app.schemas.operator import (
    BalanceResponse,
    CreditResponse,
    DebitResponse,
    GameLaunchResponse,
    RefundResponse,
    RollbackResponse,
)


class BaseGameProvider(ABC):
    """
    Base for a game provider module.
    Each provider must implement:
    - name: provider identifier
    - register_operator_routes: add operator API routes (game launch, balance, debit, credit, etc.)
    - register_provider_routes: add provider-facing routes (webhooks/callbacks from the game provider)
    """

    name: str = ""

    def __init__(self, pam: PamClient, config: dict[str, Any]) -> None:
        self.pam = pam
        self.config = config

    def operator_router(self, prefix: str) -> APIRouter:
        """Return router for operator API (used by casino)."""
        router = APIRouter(prefix=prefix, tags=[f"operator-{self.name}"])
        self._register_operator_routes(router)
        return router

    def provider_router(self, prefix: str) -> APIRouter:
        """Return router for provider-facing API (callbacks from game provider)."""
        router = APIRouter(prefix=prefix, tags=[f"provider-{self.name}"])
        self._register_provider_routes(router)
        return router

    def _register_operator_routes(self, router: APIRouter) -> None:
        """Override to add operator endpoints. Default: standard balance/debit/credit/refund/rollback + game launch."""
        # Subclasses can override to add provider-specific behaviour or delegate to base
        pass

    def _register_provider_routes(self, router: APIRouter) -> None:
        """Override to add provider callbacks (e.g. game round result webhooks)."""
        pass

    # Optional: override these if provider needs custom logic
    async def game_launch(
        self,
        player_id: str,
        game_id: str,
        currency: str = "USD",
        language: str | None = None,
        return_url: str | None = None,
        metadata: dict[str, str] | None = None,
    ) -> GameLaunchResponse:
        """Launch a game session. Override in provider."""
        raise NotImplementedError(f"Provider {self.name} does not implement game_launch")

    async def balance(self, player_id: str, currency: str = "USD") -> BalanceResponse:
        """Get balance via PAM."""
        res = await self.pam.get_balance(player_id, currency)
        return BalanceResponse(balance=res.balance, currency=res.currency)

    async def debit(
        self,
        player_id: str,
        amount: int,
        currency: str,
        transaction_id: str,
        game_id: str | None = None,
        round_id: str | None = None,
        reference: str | None = None,
    ) -> DebitResponse:
        """Debit via PAM."""
        from app.schemas.pam import PamDebitRequest

        req = PamDebitRequest(
            player_id=player_id,
            amount=amount,
            currency=currency,
            transaction_id=transaction_id,
            game_id=game_id,
            round_id=round_id,
            reference=reference,
        )
        res = await self.pam.debit(req)
        return DebitResponse(
            transaction_id=res.transaction_id,
            balance_after=res.balance_after,
            success=res.success,
        )

    async def credit(
        self,
        player_id: str,
        amount: int,
        currency: str,
        transaction_id: str,
        game_id: str | None = None,
        round_id: str | None = None,
        reference: str | None = None,
        debit_transaction_id: str | None = None,
    ) -> CreditResponse:
        """Credit via PAM."""
        from app.schemas.pam import PamCreditRequest

        req = PamCreditRequest(
            player_id=player_id,
            amount=amount,
            currency=currency,
            transaction_id=transaction_id,
            game_id=game_id,
            round_id=round_id,
            reference=reference,
            debit_transaction_id=debit_transaction_id,
        )
        res = await self.pam.credit(req)
        return CreditResponse(
            transaction_id=res.transaction_id,
            balance_after=res.balance_after,
            success=res.success,
        )

    async def refund(
        self,
        player_id: str,
        transaction_id: str,
        reference: str | None = None,
    ) -> RefundResponse:
        """Refund via PAM."""
        from app.schemas.pam import PamRefundRequest

        req = PamRefundRequest(player_id=player_id, transaction_id=transaction_id, reference=reference)
        res = await self.pam.refund(req)
        return RefundResponse(
            transaction_id=res.transaction_id,
            balance_after=res.balance_after,
            success=res.success,
        )

    async def rollback(
        self,
        player_id: str,
        transaction_id: str,
        reference: str | None = None,
    ) -> RollbackResponse:
        """Rollback via PAM."""
        from app.schemas.pam import PamRollbackRequest

        req = PamRollbackRequest(player_id=player_id, transaction_id=transaction_id, reference=reference)
        res = await self.pam.rollback(req)
        return RollbackResponse(
            transaction_id=res.transaction_id,
            balance_after=res.balance_after,
            success=res.success,
        )
