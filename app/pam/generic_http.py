"""Generic HTTP PAM client - talks to a PAM service that implements standard endpoints."""
from __future__ import annotations

import httpx

from app.pam.base import PamClient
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


class GenericHttpPamClient(PamClient):
    """PAM client that calls a remote HTTP API (e.g. generic PAM implementation)."""

    def __init__(self, base_url: str, timeout_seconds: float = 10.0) -> None:
        self._base = base_url.rstrip("/")
        self._timeout = timeout_seconds

    async def get_balance(self, player_id: str, currency: str = "USD") -> PamBalanceResponse:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            r = await client.get(
                f"{self._base}/balance",
                params={"player_id": player_id, "currency": currency},
            )
            r.raise_for_status()
            data = r.json()
            return PamBalanceResponse(balance=data["balance"], currency=data["currency"])

    async def debit(self, request: PamDebitRequest) -> PamDebitResponse:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            r = await client.post(
                f"{self._base}/debit",
                json=request.model_dump(),
            )
            r.raise_for_status()
            data = r.json()
            return PamDebitResponse(
                transaction_id=data["transaction_id"],
                balance_after=data["balance_after"],
                success=data.get("success", True),
            )

    async def credit(self, request: PamCreditRequest) -> PamCreditResponse:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            r = await client.post(
                f"{self._base}/credit",
                json=request.model_dump(),
            )
            r.raise_for_status()
            data = r.json()
            return PamCreditResponse(
                transaction_id=data["transaction_id"],
                balance_after=data["balance_after"],
                success=data.get("success", True),
            )

    async def refund(self, request: PamRefundRequest) -> PamRefundResponse:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            r = await client.post(
                f"{self._base}/refund",
                json=request.model_dump(),
            )
            r.raise_for_status()
            data = r.json()
            return PamRefundResponse(
                transaction_id=data["transaction_id"],
                balance_after=data["balance_after"],
                success=data.get("success", True),
            )

    async def rollback(self, request: PamRollbackRequest) -> PamRollbackResponse:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            r = await client.post(
                f"{self._base}/rollback",
                json=request.model_dump(),
            )
            r.raise_for_status()
            data = r.json()
            return PamRollbackResponse(
                transaction_id=data["transaction_id"],
                balance_after=data["balance_after"],
                success=data.get("success", True),
            )
