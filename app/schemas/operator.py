"""Operator API request/response models (what the casino/operator sends)."""
from pydantic import BaseModel, Field


class GameLaunchRequest(BaseModel):
    """Request to launch a game session."""
    player_id: str
    game_id: str
    currency: str = "USD"
    language: str | None = None
    return_url: str | None = None
    metadata: dict[str, str] = Field(default_factory=dict)


class GameLaunchResponse(BaseModel):
    """Response with game URL or session token."""
    launch_url: str
    session_id: str | None = None
    expires_at: str | None = None


class BalanceRequest(BaseModel):
    """Request for player balance."""
    player_id: str
    currency: str = "USD"


class BalanceResponse(BaseModel):
    """Player balance."""
    balance: int  # in minor units (cents)
    currency: str


class DebitRequest(BaseModel):
    """Debit (stake/bet) request."""
    player_id: str
    amount: int  # minor units
    currency: str = "USD"
    transaction_id: str
    game_id: str | None = None
    round_id: str | None = None
    reference: str | None = None


class DebitResponse(BaseModel):
    """Result of debit."""
    transaction_id: str
    balance_after: int
    success: bool = True


class CreditRequest(BaseModel):
    """Credit (win/payout) request."""
    player_id: str
    amount: int
    currency: str = "USD"
    transaction_id: str
    game_id: str | None = None
    round_id: str | None = None
    reference: str | None = None
    debit_transaction_id: str | None = None


class CreditResponse(BaseModel):
    """Result of credit."""
    transaction_id: str
    balance_after: int
    success: bool = True


class RefundRequest(BaseModel):
    """Refund/cancel bet request."""
    player_id: str
    transaction_id: str  # original debit tx to refund
    reference: str | None = None


class RefundResponse(BaseModel):
    """Result of refund."""
    transaction_id: str
    balance_after: int
    success: bool = True


class RollbackRequest(BaseModel):
    """Rollback a previous credit (adjustment)."""
    player_id: str
    transaction_id: str  # credit to rollback
    reference: str | None = None


class RollbackResponse(BaseModel):
    """Result of rollback."""
    transaction_id: str
    balance_after: int
    success: bool = True
