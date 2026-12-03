import pytest

from repositories.user_repository import InMemoryUserRepository
from services.auth_service import (
    AuthService,
    InactiveUserError,
    InvalidCredentialsError,
    PBKDF2PasswordHasher,
    UserAlreadyExistsError,
)


@pytest.fixture
def auth_service() -> AuthService:
    repo = InMemoryUserRepository()
    return AuthService(user_repository=repo, password_hasher=PBKDF2PasswordHasher())


def test_register_and_login_success(auth_service: AuthService) -> None:
    session = auth_service.register(
        name="Alice Silva",
        username="Alice_01",
        plain_password="strong_password_123",
        user_id="u_alice",
    )

    assert session.user_id == "u_alice"
    assert session.username == "alice_01"

    logged_in = auth_service.login("alice_01", "strong_password_123")
    assert logged_in.user_id == "u_alice"
    assert logged_in.username == "alice_01"


def test_register_duplicate_username_raises_error(auth_service: AuthService) -> None:
    auth_service.register("Alice", "alice_01", "strong_password_123")

    with pytest.raises(UserAlreadyExistsError):
        auth_service.register("Alice Two", "ALICE_01", "another_password_123")


def test_register_short_password_raises_value_error(auth_service: AuthService) -> None:
    with pytest.raises(ValueError):
        auth_service.register("Alice", "alice_01", "123")


def test_login_wrong_password_raises_invalid_credentials(
    auth_service: AuthService,
) -> None:
    auth_service.register("Alice", "alice_01", "strong_password_123")

    with pytest.raises(InvalidCredentialsError):
        auth_service.login("alice_01", "wrong_password")


def test_login_nonexistent_user_raises_invalid_credentials(
    auth_service: AuthService,
) -> None:
    with pytest.raises(InvalidCredentialsError):
        auth_service.login("ghost_user", "any_password")


def test_login_inactive_user_raises_inactive_user_error(
    auth_service: AuthService,
) -> None:
    session = auth_service.register("Alice", "alice_01", "strong_password_123")
    user = auth_service._users.get_by_id(session.user_id)
    assert user is not None
    user.is_active = False

    with pytest.raises(InactiveUserError):
        auth_service.login("alice_01", "strong_password_123")