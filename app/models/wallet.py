from decimal import Decimal, InvalidOperation

from app.models.transaction import Transaction
from app.models.transaction_type import TransactionType


class Wallet:
    def __init__(self, user_id: str) -> None:
        if not isinstance(user_id, str):
            raise TypeError("user_id must be a string.")
        if not user_id.strip():
            raise ValueError("user_id must be a non-empty string.")

        self.user_id = user_id.strip()
        self._balance = Decimal("0.00")
        self._transactions: list[Transaction] = []
        self._positions: dict[str, Decimal] = {}

    @property
    def transactions(self) -> tuple[Transaction, ...]:
        return tuple(self._transactions)

    @property
    def balance(self) -> Decimal:
        return self._balance

    @property
    def positions(self) -> dict[str, Decimal]:
        return dict(self._positions)

    def deposit(self, amount: str) -> None:
        value = self.validate_value(amount)
        self._balance += value
        self._transactions.append(
            Transaction(
                tx_type=TransactionType.DEPOSIT,
                total=value,
                balance_after=self._balance,
            )
        )

    def withdraw(self, amount: str) -> None:
        value = self.validate_value(amount)
        if value > self._balance:
            raise ValueError("Insufficient funds.")
        self._balance -= value
        self._transactions.append(
            Transaction(
                tx_type=TransactionType.WITHDRAW,
                total=value,
                balance_after=self._balance,
            )
        )

    def transfer_to(self, receiver_wallet: "Wallet", amount: str) -> None:
        value = self.validate_value(amount)

        if not isinstance(receiver_wallet, Wallet):
            raise TypeError("receiver_wallet must be a Wallet instance.")
        if receiver_wallet is self or receiver_wallet.user_id == self.user_id:
            raise ValueError("Cannot transfer to the same wallet.")
        if value > self._balance:
            raise ValueError("Insufficient funds.")

        self._balance -= value
        receiver_wallet._balance += value

        self._transactions.append(
            Transaction(
                tx_type=TransactionType.TRANSFER_OUT,
                total=value,
                balance_after=self._balance,
                counterparty=receiver_wallet.user_id,
            )
        )
        receiver_wallet._transactions.append(
            Transaction(
                tx_type=TransactionType.TRANSFER_IN,
                total=value,
                balance_after=receiver_wallet._balance,
                counterparty=self.user_id,
            )
        )

    @staticmethod
    def validate_value(number: str) -> Decimal:
        if not isinstance(number, str):
            raise TypeError(
                "The value must be a formatted string. (ex.: '150.00')."
            )

        try:
            value = Decimal(number.strip())
        except InvalidOperation:
            raise ValueError(f"Invalid value: '{number}'.")

        if not value.is_finite():
            raise ValueError("The value must be finite.")

        if value <= Decimal("0.00"):
            raise ValueError("The value must be a number greater than 0.")

        if value.as_tuple().exponent < -2:
            raise ValueError("The value can't have more than 2 decimal places.")

        return value.quantize(Decimal("0.01"))