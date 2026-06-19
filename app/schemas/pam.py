"""PAM (Player Account Management) API models - internal to aggregator ↔ PAM."""
from pydantic import BaseModel, Field


class PamBalanceResponse(BaseModel):
    """Balance from PAM."""
    balance: int
    currency: str


class PamDebitRequest(BaseModel):
    """Debit request to PAM."""
    player_id: str
    amount: int
    currency: str = "USD"
    transaction_id: str
    game_id: str | None = None
    round_id: str | None = None
    reference: str | None = None


class PamDebitResponse(BaseModel):
    """PAM debit result."""
    transaction_id: str
    balance_after: int
    success: bool = True


class PamCreditRequest(BaseModel):
    """Credit request to PAM."""
    player_id: str
    amount: int
    currency: str = "USD"
    transaction_id: str
    game_id: str | None = None
    round_id: str | None = None
    reference: str | None = None
    debit_transaction_id: str | None = None


class PamCreditResponse(BaseModel):
    """PAM credit result."""
    transaction_id: str
    balance_after: int
    success: bool = True


class PamRefundRequest(BaseModel):
    """Refund request to PAM."""
    player_id: str
    transaction_id: str
    reference: str | None = None


class PamRefundResponse(BaseModel):
    """PAM refund result."""
    transaction_id: str
    balance_after: int
    success: bool = True


class PamRollbackRequest(BaseModel):
    """Rollback request to PAM."""
    player_id: str
    transaction_id: str
    reference: str | None = None


class PamRollbackResponse(BaseModel):
    """PAM rollback result."""
    transaction_id: str
    balance_after: int
    success: bool = True
