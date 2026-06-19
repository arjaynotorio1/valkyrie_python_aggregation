"""In-memory mock PAM for development and testing."""
from __future__ import annotations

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


class MockPamClient(PamClient):
    """In-memory wallet: balance per (player_id, currency). No persistence."""

    def __init__(self) -> None:
        # (player_id, currency) -> balance (minor units)
        self._balances: dict[tuple[str, str], int] = {}
        # transaction_id -> (player_id, currency, amount, "debit"|"credit")
        self._transactions: dict[str, tuple[str, str, int, str]] = {}

    def _key(self, player_id: str, currency: str) -> tuple[str, str]:
        return (player_id, currency)

    def _balance(self, player_id: str, currency: str) -> int:
        return self._balances.get(self._key(player_id, currency), 0)

    def _set_balance(self, player_id: str, currency: str, balance: int) -> None:
        self._balances[self._key(player_id, currency)] = balance

    async def get_balance(self, player_id: str, currency: str = "USD") -> PamBalanceResponse:
        return PamBalanceResponse(balance=self._balance(player_id, currency), currency=currency)

    async def debit(self, request: PamDebitRequest) -> PamDebitResponse:
        key = self._key(request.player_id, request.currency)
        current = self._balances.get(key, 0)
        if current < request.amount:
            return PamDebitResponse(
                transaction_id=request.transaction_id,
                balance_after=current,
                success=False,
            )
        new_balance = current - request.amount
        self._balances[key] = new_balance
        self._transactions[request.transaction_id] = (
            request.player_id,
            request.currency,
            request.amount,
            "debit",
        )
        return PamDebitResponse(
            transaction_id=request.transaction_id,
            balance_after=new_balance,
            success=True,
        )

    async def credit(self, request: PamCreditRequest) -> PamCreditResponse:
        key = self._key(request.player_id, request.currency)
        current = self._balances.get(key, 0)
        new_balance = current + request.amount
        self._balances[key] = new_balance
        self._transactions[request.transaction_id] = (
            request.player_id,
            request.currency,
            request.amount,
            "credit",
        )
        return PamCreditResponse(
            transaction_id=request.transaction_id,
            balance_after=new_balance,
            success=True,
        )

    async def refund(self, request: PamRefundRequest) -> PamRefundResponse:
        if request.transaction_id not in self._transactions:
            return PamRefundResponse(
                transaction_id=request.transaction_id,
                balance_after=0,
                success=False,
            )
        player_id, currency, amount, kind = self._transactions[request.transaction_id]
        if kind != "debit":
            return PamRefundResponse(
                transaction_id=request.transaction_id,
                balance_after=self._balance(player_id, currency),
                success=False,
            )
        key = self._key(player_id, currency)
        current = self._balances.get(key, 0)
        new_balance = current + amount
        self._balances[key] = new_balance
        return PamRefundResponse(
            transaction_id=request.transaction_id,
            balance_after=new_balance,
            success=True,
        )

    async def rollback(self, request: PamRollbackRequest) -> PamRollbackResponse:
        if request.transaction_id not in self._transactions:
            return PamRollbackResponse(
                transaction_id=request.transaction_id,
                balance_after=0,
                success=False,
            )
        player_id, currency, amount, kind = self._transactions[request.transaction_id]
        if kind != "credit":
            return PamRollbackResponse(
                transaction_id=request.transaction_id,
                balance_after=self._balance(player_id, currency),
                success=False,
            )
        key = self._key(player_id, currency)
        current = self._balances.get(key, 0)
        new_balance = max(0, current - amount)
        self._balances[key] = new_balance
        return PamRollbackResponse(
            transaction_id=request.transaction_id,
            balance_after=new_balance,
            success=True,
        )
