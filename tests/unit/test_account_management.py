import pytest

from repositories.user_repository import InMemoryUserRepository
from services.auth_service import (
    AccountLockedError,
    AuthService,
    InactiveUserError,
    InvalidCredentialsError,
    PBKDF2PasswordHasher,
    UserAlreadyExistsError,
)


class FakeClock:
    def __init__(self, now: float = 1000.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


@pytest.fixture
def env():
    repo = InMemoryUserRepository()
    clock = FakeClock()
    deleted_ids: list[str] = []
    service = AuthService(
        user_repository=repo,
        password_hasher=PBKDF2PasswordHasher(),
        clock=clock,
        on_account_deleted=deleted_ids.append,
    )
    service.register("Alice", "alice_01", "secret123", user_id="u_alice")
    return service, repo, clock, deleted_ids


def test_five_failed_logins_locks_for_10_seconds_then_recovers(env) -> None:
    service, _, clock, _ = env

    for _ in range(4):
        with pytest.raises(InvalidCredentialsError):
            service.login("alice_01", "wrong_pass")

    with pytest.raises(AccountLockedError) as exc_info:
        service.login("alice_01", "wrong_pass")
    assert exc_info.value.retry_after == pytest.approx(10.0)

    # Even with the right password while locked, it must reject
    with pytest.raises(AccountLockedError):
        service.login("alice_01", "secret123")

    # After 10 seconds, login succeeds
    clock.advance(10.0)
    session = service.login("alice_01", "secret123")
    assert session.user_id == "u_alice"


def test_change_password_success_and_validation(env) -> None:
    service, _, _, _ = env

    service.change_password("u_alice", "secret123", "new_secret456")

    with pytest.raises(InvalidCredentialsError):
        service.login("alice_01", "secret123")

    session = service.login("alice_01", "new_secret456")
    assert session.user_id == "u_alice"

    with pytest.raises(ValueError):
        service.change_password("u_alice", "new_secret456", "new_secret456")


def test_change_username_success_and_conflict(env) -> None:
    service, _, _, _ = env
    service.register("Bob", "bob_01", "secret123", user_id="u_bob")

    with pytest.raises(UserAlreadyExistsError):
        service.change_username("u_alice", "BOB_01")

    updated = service.change_username("u_alice", "  Alice_New  ")
    assert updated == "alice_new"

    session = service.login("alice_new", "secret123")
    assert session.user_id == "u_alice"


def test_deactivate_and_activate_account(env) -> None:
    service, _, _, _ = env

    assert service.deactivate_account("u_alice") is False
    with pytest.raises(InactiveUserError):
        service.login("alice_01", "secret123")

    assert service.activate_account("u_alice") is True
    session = service.login("alice_01", "secret123")
    assert session.user_id == "u_alice"


def test_delete_account_permanently_removes_user(env) -> None:
    service, repo, _, deleted_ids = env

    with pytest.raises(InvalidCredentialsError):
        service.delete_account("u_alice", "wrong_pass")

    service.delete_account("u_alice", "secret123")
    assert repo.get_by_id("u_alice") is None
    assert deleted_ids == ["u_alice"]

    with pytest.raises(InvalidCredentialsError):
        service.login("alice_01", "secret123")