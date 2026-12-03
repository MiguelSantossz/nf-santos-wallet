from decimal import Decimal
import pytest

from models.user import User
from repositories.user_repository import InMemoryUserRepository
from repositories.wallet_repository import InMemoryWalletRepository
from services.wallet_service import WalletService


@pytest.fixture
def service_and_repos():
    user_repo = InMemoryUserRepository()
    wallet_repo = InMemoryWalletRepository()

    alice = User(name="Alice", username="alice", password_hash="hash_1", user_id="u_alice")
    bob = User(name="Bob", username="bob", password_hash="hash_2", user_id="u_bob")
    user_repo.save_user(alice)
    user_repo.save_user(bob)

    service = WalletService(wallet_repository=wallet_repo, user_repository=user_repo)
    return service, user_repo, wallet_repo


def test_wallet_lifecycle_deposit_withdraw_and_transfer(service_and_repos) -> None:
    service, _, _ = service_and_repos

    service.create_wallet("u_alice")
    service.create_wallet("u_bob")

    service.deposit("u_alice", "300.00")
    service.withdraw("u_alice", "50.00")
    service.transfer("u_alice", "u_bob", "100.00")

    assert service.get_wallet("u_alice").balance == Decimal("150.00")
    assert service.get_wallet("u_bob").balance == Decimal("100.00")


def test_create_wallet_for_nonexistent_user_raises_value_error(
    service_and_repos,
) -> None:
    service, _, _ = service_and_repos

    with pytest.raises(ValueError):
        service.create_wallet("u_inexistente")


def test_create_duplicate_wallet_raises_value_error(service_and_repos) -> None:
    service, _, _ = service_and_repos

    service.create_wallet("u_alice")
    with pytest.raises(ValueError):
        service.create_wallet("u_alice")


def test_get_missing_wallet_raises_value_error(service_and_repos) -> None:
    service, _, _ = service_and_repos

    with pytest.raises(ValueError):
        service.get_wallet("u_alice")