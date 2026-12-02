from decimal import Decimal, InvalidOperation, ROUND_UNNECESSARY

class Wallet:
    def __init__(self, user_id: str) -> None:
        if not isinstance(user_id,str) or not user_id.strip():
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
            raise TypeError("The value must be a formated string. (ex.: '150.00').")

        try:
            value = Decimal(number.strip())
        except InvalidOperation:
            raise ValueError(f"invalid value: '{number}'.") 

        if not value.is_finite():
            raise ValueError("The value must be finite.")

        if value <= Decimal("0.00"):
            raise ValueError("The value must be a number bigger than 0.")

        try:
            return value.quantize(Decimal("0.01"), rounding=ROUND_UNNECESSARY)
        except InvalidOperation:
            raise ValueError("The value can't have more than 2 decimal cases.")