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
    
    user_repo.save_user(alice)


    service = WalletService(wallet_repository=wallet_repo, user_repository=user_repo)
    return service, user_repo, wallet_repo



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