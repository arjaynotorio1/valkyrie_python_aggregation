"""Example game provider: standard operator endpoints + stub game launch + no provider callbacks."""
from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.provider.base import BaseGameProvider
from app.schemas.operator import (
    BalanceRequest,
    BalanceResponse,
    CreditRequest,
    CreditResponse,
    DebitRequest,
    DebitResponse,
    GameLaunchRequest,
    GameLaunchResponse,
    RefundRequest,
    RefundResponse,
    RollbackRequest,
    RollbackResponse,
)


class ExampleProvider(BaseGameProvider):
    """Example provider with full operator API and a stub game launch."""

    name = "example"

    def _register_operator_routes(self, router: APIRouter) -> None:
        @router.post("/game/launch", response_model=GameLaunchResponse)
        async def launch(req: GameLaunchRequest) -> GameLaunchResponse:
            return await self.game_launch(
                player_id=req.player_id,
                game_id=req.game_id,
                currency=req.currency,
                language=req.language,
                return_url=req.return_url,
                metadata=req.metadata or {},
            )

        @router.post("/balance", response_model=BalanceResponse)
        async def get_balance(req: BalanceRequest) -> BalanceResponse:
            return await self.balance(req.player_id, req.currency)

        @router.post("/debit", response_model=DebitResponse)
        async def debit_stake(req: DebitRequest) -> DebitResponse:
            return await self.debit(
                player_id=req.player_id,
                amount=req.amount,
                currency=req.currency,
                transaction_id=req.transaction_id,
                game_id=req.game_id,
                round_id=req.round_id,
                reference=req.reference,
            )

        @router.post("/credit", response_model=CreditResponse)
        async def credit_win(req: CreditRequest) -> CreditResponse:
            return await self.credit(
                player_id=req.player_id,
                amount=req.amount,
                currency=req.currency,
                transaction_id=req.transaction_id,
                game_id=req.game_id,
                round_id=req.round_id,
                reference=req.reference,
                debit_transaction_id=req.debit_transaction_id,
            )

        @router.post("/refund", response_model=RefundResponse)
        async def refund_tx(req: RefundRequest) -> RefundResponse:
            return await self.refund(
                player_id=req.player_id,
                transaction_id=req.transaction_id,
                reference=req.reference,
            )

        @router.post("/rollback", response_model=RollbackResponse)
        async def rollback_tx(req: RollbackRequest) -> RollbackResponse:
            return await self.rollback(
                player_id=req.player_id,
                transaction_id=req.transaction_id,
                reference=req.reference,
            )

    async def game_launch(
        self,
        player_id: str,
        game_id: str,
        currency: str = "USD",
        language: str | None = None,
        return_url: str | None = None,
        metadata: dict[str, str] | None = None,
    ) -> GameLaunchResponse:
        # Stub: in a real provider you would call the game provider API to get a launch URL
        base = self.config.get("base_url", "https://games.example.com")
        launch_url = f"{base}/play?game={game_id}&player={player_id}&currency={currency}"
        return GameLaunchResponse(launch_url=launch_url, session_id=f"session-{player_id}-{game_id}")

    def _register_provider_routes(self, router: APIRouter) -> None:
        # Example: webhook that the game provider would call to notify round result
        @router.post("/webhook/round")
        async def round_webhook(request: Request) -> JSONResponse:
            body = await request.json()
            # In production: validate signature, map to debit/credit, call self.debit/self.credit
            return JSONResponse(content={"received": True, "provider": self.name})
