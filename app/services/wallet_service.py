from models.wallet import Wallet
from repositories.user_repository import InMemoryUserRepository
from repositories.wallet_repository import InMemoryWalletRepository


class WalletService:
    def __init__(
        self,
        wallet_repository: InMemoryWalletRepository | None = None,
        user_repository: InMemoryUserRepository | None = None,
    ) -> None:
        self._wallets = wallet_repository or InMemoryWalletRepository()
        self._users = user_repository

    def create_wallet(self, user_id: str) -> Wallet:
        if self._users is not None and self._users.get_by_id(user_id) is None:
            raise ValueError(f"User '{user_id}' does not exist.")

        existing = self._wallets.get_by_user_id(user_id)
        if existing is not None:
            raise ValueError(f"Wallet for user '{user_id}' already exists.")

        wallet = Wallet(user_id=user_id)
        self._wallets.save_wallet(wallet)
        return wallet

    def get_wallet(self, user_id: str) -> Wallet:
        wallet = self._wallets.get_by_user_id(user_id)
        if wallet is None:
            raise ValueError(f"Wallet for user '{user_id}' not found.")
        return wallet

    def deposit(self, user_id: str, amount: str) -> Wallet:
        wallet = self.get_wallet(user_id)
        wallet.deposit(amount)
        return wallet

    def withdraw(self, user_id: str, amount: str) -> Wallet:
        wallet = self.get_wallet(user_id)
        wallet.withdraw(amount)
        return wallet

    def transfer(self, sender_user_id: str, receiver_user_id: str, amount: str) -> None:
        sender_wallet = self.get_wallet(sender_user_id)
        receiver_wallet = self.get_wallet(receiver_user_id)
        sender_wallet.transfer_to(receiver_wallet, amount)