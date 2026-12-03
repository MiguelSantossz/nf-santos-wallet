from decimal import Decimal, InvalidOperation

class Wallet:
    def __init__(self, user_id: str) -> None:
        if not isinstance(user_id, str):
            raise TypeError("user_id must be a string.")
        if not user_id.strip():
            raise ValueError("user_id must be a non-empty string.")
        
        self.user_id = user_id.strip()
        self._balance = Decimal("0.00")
        self._transactions: list = []
        self._positions: list = []

    @property
    def transactions(self) -> tuple:
        return tuple(self._transactions)

    @property
    def balance(self) -> Decimal:
        return self._balance

    @property
    def positions(self) -> tuple:
        return tuple(self._positions)

    def deposit(self, deposit: str) -> None:
        value = self.validate_value(deposit)
        self._balance += value

    def withdraw(self, withdraw: str) -> None:
        value = self.validate_value(withdraw)
        if value > self._balance:
            raise ValueError("Insufficient funds.")
        self._balance -= value
        
    def transfer(self,value: str, reciver:str) -> None:
        ...
    
    @staticmethod
    def validate_value(number: str) -> Decimal:
        if not isinstance(number, str):
            raise TypeError("The value must be a formatted string. (ex.: '150.00').")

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