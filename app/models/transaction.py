from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from app.models.transaction_type import TransactionType


@dataclass(frozen=True)
class Transaction:
    tx_type: TransactionType
    total: Decimal
    balance_after: Decimal | None = None
    quantity: Decimal | None = None
    asset: str | None = None
    counterparty: str | None = None
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    id: UUID = field(default_factory=uuid4)

    def __str__(self) -> str:
        time_str = self.timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")
        balance_str = (
            f" | balance: {self.balance_after}" if self.balance_after is not None else ""
        )

        if self.tx_type in (TransactionType.DEPOSIT, TransactionType.WITHDRAW):
            return f"[{time_str}] {self.tx_type.value}: {self.total}{balance_str}"

        if self.tx_type in (TransactionType.TRANSFER_OUT, TransactionType.TRANSFER_IN):
            party = f" ({self.counterparty})" if self.counterparty else ""
            return f"[{time_str}] {self.tx_type.value}{party}: {self.total}{balance_str}"

        asset_str = self.asset or "UNKNOWN"
        qty_str = f"{self.quantity}x " if self.quantity is not None else ""
        return (
            f"[{time_str}] {self.tx_type.value} {qty_str}{asset_str} "
            f"(total: {self.total}){balance_str}"
        )