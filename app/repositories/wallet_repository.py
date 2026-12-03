from models.wallet import Wallet
from models.user import User

class InMemoryWalletRepository:

    def __init__(self) -> None:
        self._wallets_by_id: dict[str, Wallet] = {}

    def save_wallet(self, id_wallet: dict[str, Wallet]) -> None:
        if not isinstance(id_wallet ,dict):
            raise TypeError("Expected a Dict instance.")
        self._wallets_by_id.update(id_wallet)

    def get_by_id(self, wallet_id: str) -> Wallet | None:
        if not isinstance(wallet_id, str) or not wallet_id.strip():
            return None
        return self._wallets_by_id.get(wallet_id.strip())
            