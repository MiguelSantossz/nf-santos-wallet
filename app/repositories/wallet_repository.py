# repositories/wallet_repository.py
from models.wallet import Wallet


class InMemoryWalletRepository:
    def __init__(self) -> None:
        self._wallets_by_user_id: dict[str, Wallet] = {}

    def save_wallet(self, wallet: Wallet) -> None:
        if not isinstance(wallet, Wallet):
            raise TypeError("Expected a Wallet instance.")
        self._wallets_by_user_id[wallet.user_id] = wallet

    def get_by_user_id(self, user_id: str) -> Wallet | None:
        if not isinstance(user_id, str) or not user_id.strip():
            return None
        return self._wallets_by_user_id.get(user_id.strip())

    def delete_by_user_id(self, user_id: str) -> bool:
        if not isinstance(user_id, str) or not user_id.strip():
            return False
        return self._wallets_by_user_id.pop(user_id.strip(), None) is not None

    def list_wallets(self) -> list[Wallet]:
        return list(self._wallets_by_user_id.values())